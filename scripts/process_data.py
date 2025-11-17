import json
from pathlib import Path
import datetime
import geopandas as gpd
import zipfile
import tempfile
import shutil

# --- Configuration ---
BASE_DIR = Path(__file__).parent.parent
SHAPEFILE_DIR = BASE_DIR / 'data' / 'Ice Data' / 'shapefiles'
OUTPUT_DIR = BASE_DIR / 'frontend' / 'public'
OUTPUT_PATH = OUTPUT_DIR / 'forecast.json'

def find_latest_shapefile():
    """
    Finds the latest shapefile (by date in filename) in the shapefiles directory.
    Returns the path to the extracted shapefile.
    """
    print(f"Searching for shapefiles in {SHAPEFILE_DIR}...")
    zip_files = list(SHAPEFILE_DIR.glob('*.zip'))

    if not zip_files:
        print("No zip files found!")
        return None

    # Sort by filename (which contains date in YYYYMMDD format)
    zip_files.sort(reverse=True)
    latest_zip = zip_files[0]

    print(f"Found latest shapefile: {latest_zip.name}")

    # Extract to temporary directory
    temp_dir = BASE_DIR / 'temp_shapefile'
    temp_dir.mkdir(exist_ok=True)

    # Clear previous files
    for item in temp_dir.glob('*'):
        if item.is_file():
            item.unlink()

    print(f"Extracting {latest_zip.name}...")
    with zipfile.ZipFile(latest_zip, 'r') as zip_ref:
        zip_ref.extractall(temp_dir)

    # Find the .shp file
    shp_files = list(temp_dir.glob('*.shp'))
    if shp_files:
        print(f"Extracted shapefile: {shp_files[0].name}")
        return shp_files[0]

    return None

def load_shapefile(file_path):
    """
    Loads a shapefile into a GeoDataFrame.
    """
    print(f"Loading shapefile from {file_path}...")
    try:
        gdf = gpd.read_file(file_path)
        print("Shapefile loaded successfully.")
        return gdf
    except Exception as e:
        print(f"Error loading shapefile: {e}")
        return None

def process_shapefile_data(gdf, file_date):
    """
    Processes the GeoDataFrame into a simpler format for the frontend.
    Converts Point data to grid cells (polygons) for visualization.
    """
    if gdf is None or gdf.empty:
        print("Error: Invalid or empty GeoDataFrame.")
        return None

    print(f"Processing data for {file_date}...")

    features = []
    # Reproject to WGS84 (lat/lon) if it's not already
    if gdf.crs.to_epsg() != 4326:
        print(f"Reprojecting from EPSG:{gdf.crs.to_epsg()} to EPSG:4326...")
        gdf = gdf.to_crs(epsg=4326)

    # Concentration mapping for CT codes (if available)
    concentration_map = {
        "00": 0, "55": 0,   # Ice Free
        "01": 5,          # < 1/10
        "10": 20, "12": 20, "13": 20, "20": 20, "23": 20, "24": 20, "30": 20, # 1/10 - 3/10
        "34": 50, "35": 50, "40": 50, "45": 50, "46": 50, "50": 50, "56": 50, "57": 50, "60": 50, "67": 50, # 4/10 - 6/10
        "68": 75, "70": 75, "78": 75, "79": 75, "80": 75, # 7/10 - 8/10
        "81": 95, "89": 95, "90": 95, "91": 95, # 9/10 - 10/10
        "92": 100,         # Fast Ice
        "99": -1,         # Undetermined / Unknown
    }

    # Sample every Nth point to reduce data size
    sample_rate = 10  # Take every 10th point

    for index, row in gdf.iterrows():
        # Skip points based on sample rate
        if index % sample_rate != 0:
            continue

        # Try to get concentration from different possible column names
        if 'iceconc' in gdf.columns:
            concentration = row.get('iceconc', 0) / 100.0  # Already in percentage
        elif 'CT' in gdf.columns:
            concentration_code = row.get('CT')
            concentration = concentration_map.get(concentration_code, 0) / 100.0
        else:
            concentration = 0.5  # Default value if no concentration info

        # Skip ice-free areas to reduce data size
        if concentration <= 0:
            continue

        geom = row['geometry']

        # If it's a Point, convert to a small square polygon (grid cell)
        if geom.geom_type == 'Point':
            lon, lat = geom.x, geom.y
            # Create a small square around the point (approximately 10km x 10km)
            delta = 0.1  # degrees (larger cells to compensate for sampling)
            polygon_coords = [[
                [round(lon - delta, 4), round(lat - delta, 4)],
                [round(lon + delta, 4), round(lat - delta, 4)],
                [round(lon + delta, 4), round(lat + delta, 4)],
                [round(lon - delta, 4), round(lat + delta, 4)],
                [round(lon - delta, 4), round(lat - delta, 4)]
            ]]
        elif geom.geom_type == 'Polygon':
            # Use the polygon coordinates directly
            polygon_coords = [list(geom.exterior.coords)]
        elif geom.geom_type == 'MultiPolygon':
            # Use the first polygon
            polygon_coords = [list(geom.geoms[0].exterior.coords)]
        else:
            continue

        features.append({
            "concentration": round(concentration, 2),
            "geometry": polygon_coords
        })

    print(f"Processed {len(features)} ice features (filtered out ice-free areas).")

    return {
        "date": file_date,
        "narrative": f"Ice analysis for {file_date}. Data contains {len(features)} ice-covered areas with concentration > 0%.",
        "ice_fields": features
    }

def generate_forecast(today_data):
    """
    Generates a 4-day forecast using a persistence model.
    """
    if not today_data:
        return []

    print("Generating 4-day forecast using persistence model...")
    forecast = []
    base_date = datetime.datetime.strptime(today_data['date'], '%Y-%m-%d')

    for i in range(4):
        current_date = base_date + datetime.timedelta(days=i)
        day_label = f"Today +{i}"
        if i == 0:
            day_label = "Today"

        forecast.append({
            "day": day_label,
            "date": current_date.strftime('%Y-%m-%d'),
            "narrative": f"Forecast for {current_date.strftime('%B %d, %Y')}. Ice conditions are expected to be similar to today.",
            "ice_fields": today_data['ice_fields']
        })
    print("Forecast generated.")
    return forecast

def save_output(forecast_data):
    """
    Saves the generated forecast data to a JSON file for the frontend.
    """
    print(f"Saving forecast to {OUTPUT_PATH}...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, 'w') as f:
        json.dump(forecast_data, f, indent=2)
    print("Output saved successfully.")

def main():
    """
    Main function to run the data processing pipeline.
    """
    print("--- Starting Data Processing Pipeline ---")

    # Find and extract the latest shapefile
    shapefile_path = find_latest_shapefile()

    if shapefile_path is None:
        print("Pipeline failed: Could not find shapefile.")
        return

    # Extract date from filename
    file_date_str = shapefile_path.stem
    file_date = datetime.datetime.strptime(file_date_str, '%Y%m%d').strftime('%Y-%m-%d')

    gdf = load_shapefile(shapefile_path)

    if gdf is not None:
        today_data = process_shapefile_data(gdf, file_date)
        if today_data:
            full_forecast = generate_forecast(today_data)
            save_output(full_forecast)
        else:
            print("Pipeline failed during data processing.")
    else:
        print("Pipeline failed: Could not load data.")

    print("--- Data Processing Pipeline Finished ---")

if __name__ == "__main__":
    main()

