import { useState, useEffect } from 'react';
import { Layout, Typography, Radio, Space, Card } from 'antd';
import { MapContainer, TileLayer, Polygon, Tooltip } from 'react-leaflet';
import Legend from './Legend'; // Import the Legend component
import 'leaflet/dist/leaflet.css';

const { Header, Content, Footer } = Layout;
const { Title, Paragraph } = Typography;

// Center coordinates for the Great Lakes
const center = [45.0, -85.0];

// Function to determine color based on ice concentration
const getColor = (concentration) => {
  if (concentration > 0.8) return 'red';
  if (concentration > 0.5) return 'orange';
  if (concentration > 0.2) return 'yellow';
  if (concentration > 0) return 'lightblue';
  return 'blue'; // Water
};

function App() {
  const [day, setDay] = useState('Today');
  const [forecasts, setForecasts] = useState([]);
  const [currentForecast, setCurrentForecast] = useState(null);

  useEffect(() => {
    fetch('/forecast.json')
      .then(response => response.json())
      .then(data => {
        setForecasts(data);
        setCurrentForecast(data.find(f => f.day === 'Today'));
      })
      .catch(error => console.error('Error fetching forecast data:', error));
  }, []);

  const onDayChange = (e) => {
    const selectedDay = e.target.value;
    setDay(selectedDay);
    setCurrentForecast(forecasts.find(f => f.day === selectedDay));
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center' }}>
        <Title level={3} style={{ color: 'white', margin: 0 }}>MiSpace Hackathon 2025: Great Lakes Ice Monitoring</Title>
      </Header>
      <Content style={{ padding: '24px 48px' }}>
        <Space direction="vertical" size="large" style={{ display: 'flex' }}>
          <Radio.Group onChange={onDayChange} value={day} optionType="button" buttonStyle="solid">
            {forecasts.map((forecast, index) => (
              <Radio.Button key={index} value={forecast.day}>
                {forecast.day}
              </Radio.Button>
            ))}
          </Radio.Group>

          <div style={{ position: 'relative' }}>
            <MapContainer center={center} zoom={6} style={{ height: '60vh', width: '100%' }}>
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              />
              {currentForecast?.ice_fields.map((field, idx) => {
                // Leaflet expects [lat, lng], but GeoJSON is [lng, lat], so we need to swap them.
                const positions = field.geometry[0].map(p => [p[1], p[0]]);
                return (
                  <Polygon
                    key={idx}
                    positions={positions}
                    pathOptions={{ color: getColor(field.concentration), fillColor: getColor(field.concentration), fillOpacity: 0.7, weight: 1 }}
                  >
                    <Tooltip>Ice Concentration: {(field.concentration * 100).toFixed(0)}%</Tooltip>
                  </Polygon>
                );
              })}
            </MapContainer>
            <Legend />
          </div>

          <Card title={`Forecast Narrative for ${currentForecast?.date}`}>
            <Paragraph>{currentForecast?.narrative}</Paragraph>
          </Card>
        </Space>
      </Content>
      <Footer style={{ textAlign: 'center' }}>
        MiSpace Hackathon 2025 © Created for DevPost
      </Footer>
    </Layout>
  );
}

export default App;