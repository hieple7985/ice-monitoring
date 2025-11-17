import React from 'react';
import { Card } from 'antd';

const legendData = [
  { color: 'red', label: '> 80% (Heavy Ice)' },
  { color: 'orange', label: '50-80% (Moderate Ice)' },
  { color: 'yellow', label: '20-50% (Light Ice)' },
  { color: 'lightblue', label: '< 20% (Open Water/Very Light Ice)' },
];

const Legend = () => {
  return (
    <Card title="Legend" size="small" style={{ position: 'absolute', bottom: 20, right: 20, zIndex: 1000 }}>
      {legendData.map((item, index) => (
        <div key={index} style={{ display: 'flex', alignItems: 'center', marginBottom: '4px' }}>
          <div style={{ width: '18px', height: '18px', backgroundColor: item.color, marginRight: '8px', border: '1px solid #ccc' }}></div>
          <span>{item.label}</span>
        </div>
      ))}
    </Card>
  );
};

export default Legend;
