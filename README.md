# Great Lakes Ice Monitoring & Forecasting System

## MiSpace Hackathon 2025 - Team 011

### Overview
This project provides a web-based tool for monitoring and forecasting ice conditions on the Great Lakes, designed to support the U.S. Coast Guard in their operations.

### Features
- **Real-time Ice Visualization**: Interactive map displaying ice coverage and concentration across the Great Lakes
- **4-Day Forecast**: Predictive modeling of ice conditions for operational planning
- **Color-coded Ice Concentration**: Easy-to-understand visual representation of ice density
- **Historical Data Analysis**: Based on NOAA Great Lakes ice data

### Technology Stack
- **Frontend**: React + Vite, Ant Design, Leaflet for mapping
- **Data Processing**: Python with GeoPandas for shapefile processing
- **Data Source**: NOAA Great Lakes Environmental Research Laboratory ice data

### Project Structure
```
ice-monitoring/
├── data/                    # Ice data (shapefiles, netCDF)
├── frontend/               # React application
│   ├── src/
│   │   ├── App.jsx        # Main application component
│   │   └── Legend.jsx     # Map legend component
│   └── public/
│       └── forecast.json  # Generated forecast data
├── scripts/
│   └── process_data.py    # Data processing pipeline
└── requirements.txt       # Python dependencies
```

### Setup Instructions

#### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

#### Installation

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install frontend dependencies**:
```bash
cd frontend
npm install
```

#### Running the Application

1. **Generate forecast data**:
```bash
python scripts/process_data.py
```

2. **Start the development server**:
```bash
cd frontend
npm run dev
```

3. **Open your browser** to `http://localhost:5173`

#### Building for Production

```bash
cd frontend
npm run build
```

The built files will be in the `frontend/dist` directory.

### Data Processing

The `process_data.py` script:
1. Automatically finds the latest shapefile in the data directory
2. Extracts and processes ice concentration data
3. Converts point data to grid cells for visualization
4. Generates a 4-day persistence forecast
5. Outputs a JSON file for the frontend

### Deployment

This application can be deployed to:
- **Vercel**: Recommended for React applications
- **Netlify**: Alternative static hosting
- **GitHub Pages**: For public demos

### Future Enhancements
- Advanced ML-based forecasting models
- Integration with real-time weather data
- Mobile-responsive design improvements
- Historical trend analysis
- Alert system for critical ice conditions

### Team
MiSpace Hackathon 2025 - Team 011

### License
Created for DevPost MiSpace Hackathon 2025

### Acknowledgments
- NOAA Great Lakes Environmental Research Laboratory for ice data
- U.S. Coast Guard for operational requirements
- MiSpace Hackathon organizers

