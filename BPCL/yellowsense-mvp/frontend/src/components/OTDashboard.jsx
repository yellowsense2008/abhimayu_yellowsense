import { useState, useEffect } from 'react';
import { Paper, Typography, Box, Grid, Divider } from '@mui/material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { API_BASE_URL } from '../config';

const SensorCard = ({ title, value, unit, status }) => (
  <Paper sx={{ p: 2, textAlign: 'center', bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
    <Typography variant="body2" color="text.secondary">
      {title}
    </Typography>
    <Typography variant="h4" sx={{ my: 1, color: 'text.primary' }}>
      {value}
    </Typography>
    <Typography variant="caption" color="text.secondary">{unit}</Typography>
    <Box
      sx={{
        mt: 1,
        width: 12,
        height: 12,
        bgcolor: status === 'normal' ? '#4caf50' : '#f44336',
        borderRadius: '50%',
        margin: '0 auto',
      }}
    />
  </Paper>
);

function OTDashboard() {
  const [otData, setOtData] = useState([]);
  const [currentSensors, setCurrentSensors] = useState({
    temperature: 70,
    pressure: 90,
    flow_rate: 175,
    vibration: 0.3,
  });

  useEffect(() => {
    const fetchOTData = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/ot-data`);
        const data = await response.json();

        setCurrentSensors(data.sensors);

        setOtData((prev) => {
          const updated = [...prev, { time: new Date().toLocaleTimeString(), ...data.sensors }];
          return updated.slice(-20); // Keep last 20 points
        });
      } catch {
        console.log('Backend not connected yet');
      }
    };

    fetchOTData();
    const interval = setInterval(fetchOTData, 2000);

    return () => clearInterval(interval);
  }, []);

  return (
    <Paper sx={{ p: 3, height: 500, overflow: 'auto', bgcolor: 'background.paper' }}>
      <Typography variant="h5" gutterBottom color="text.primary">
        OT Dashboard - PLC/SCADA Monitoring
      </Typography>
      <Divider sx={{ mb: 2 }} />

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} sm={3}>
          <SensorCard
            title="Temperature"
            value={currentSensors.temperature.toFixed(1)}
            unit="°C"
            status="normal"
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <SensorCard
            title="Pressure"
            value={currentSensors.pressure.toFixed(1)}
            unit="PSI"
            status="normal"
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <SensorCard
            title="Flow Rate"
            value={currentSensors.flow_rate.toFixed(1)}
            unit="L/min"
            status="normal"
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <SensorCard
            title="Vibration"
            value={currentSensors.vibration.toFixed(2)}
            unit="mm/s"
            status="normal"
          />
        </Grid>
      </Grid>

      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={otData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="temperature" stroke="#f44336" />
          <Line type="monotone" dataKey="pressure" stroke="#2196f3" />
          <Line type="monotone" dataKey="flow_rate" stroke="#4caf50" />
        </LineChart>
      </ResponsiveContainer>
    </Paper>
  );
}

export default OTDashboard;