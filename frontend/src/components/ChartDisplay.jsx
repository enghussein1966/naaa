import React from 'react';
import './ChartDisplay.css';

const ChartDisplay = ({ data, type = 'line' }) => {
  // هذا مكون بسيط، يمكن استخدام مكتبة مثل Chart.js أو Recharts
  return (
    <div className="chart-display">
      <div className="chart-placeholder">
        <p>الرسم البياني ({type})</p>
        <p>البيانات: {JSON.stringify(data)}</p>
      </div>
    </div>
  );
};

export default ChartDisplay;
