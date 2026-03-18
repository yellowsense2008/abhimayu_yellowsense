import { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Typography,
  Box,
  AppBar,
  Toolbar,
  Tabs,
  Tab,
} from '@mui/material';
import SecurityIcon from '@mui/icons-material/Security';
import MetricsCards from './MetricsCards';
import OTITDashboard from './OTITDashboard';
import FraudDashboard from './FraudDashboard';
import ComplianceDashboard from './ComplianceDashboard';
import DataProtectionDashboard from './DataProtectionDashboard';
import DemoControls from './DemoControls';
import { API_BASE_URL } from '../config';

function Dashboard() {
  const [metrics, setMetrics] = useState({
    total_alerts: 0,
    critical_threats: 0,
    systems_monitored: 24,
    detection_rate: 98.5,
    uptime: 99.7,
  });
  const [alerts, setAlerts] = useState([]);
  const [refresh, setRefresh] = useState(0);
  const [activeTab, setActiveTab] = useState(0);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  useEffect(() => {
    // Fetch metrics
    const fetchMetrics = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/metrics`);
        const data = await response.json();
        setMetrics(data);
      } catch {
        console.log('Backend not connected yet');
      }
    };

    // Fetch alerts
    const fetchAlerts = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/alerts`);
        const data = await response.json();
        setAlerts(data);
      } catch {
        console.log('Backend not connected yet');
      }
    };

    fetchMetrics();
    fetchAlerts();

    const interval = setInterval(() => {
      fetchMetrics();
      fetchAlerts();
    }, 3000);

    return () => clearInterval(interval);
  }, [refresh]);

  return (
    <Box sx={{ flexGrow: 1, bgcolor: 'background.default', minHeight: '100vh' }}>
      <AppBar position="static" sx={{ bgcolor: '#1A1A1A' }}>
        <Toolbar>
          <SecurityIcon sx={{ mr: 2, fontSize: 40, color: '#FFD700' }} />
          <Typography variant="h5" component="div" sx={{ flexGrow: 1, color: '#fff' }}>
            YellowSense CyberShield AI - BPCL Security Operations Center
          </Typography>
          <Typography variant="body2" sx={{ mr: 2, color: '#fff' }}>
            Live Monitoring
          </Typography>
          <Box
            sx={{
              width: 12,
              height: 12,
              bgcolor: '#4caf50',
              borderRadius: '50%',
              animation: 'pulse 2s infinite',
            }}
          />
        </Toolbar>
      </AppBar>

      <Box sx={{ bgcolor: '#FFD700', borderBottom: 1, borderColor: 'divider' }}>
        <Container maxWidth="xl">
          <Tabs
            value={activeTab}
            onChange={handleTabChange}
            textColor="inherit"
            sx={{
              '& .MuiTab-root': {
                color: '#1A1A1A',
                fontWeight: 600,
                fontSize: '1rem',
                '&.Mui-selected': {
                  color: '#1A1A1A',
                  bgcolor: 'rgba(255, 255, 255, 0.2)',
                },
              },
              '& .MuiTabs-indicator': {
                backgroundColor: '#1A1A1A',
                height: 3,
              },
            }}
          >
            <Tab label="OT/IT Security" />
            <Tab label="Fraud Detection" />
            <Tab label="Compliance & Risk" />
            <Tab label="Data Protection" />
          </Tabs>
        </Container>
      </Box>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        <MetricsCards metrics={metrics} />

        <Box sx={{ mt: 3 }}>
          {activeTab === 0 && <OTITDashboard alerts={alerts} />}
          {activeTab === 1 && <FraudDashboard />}
          {activeTab === 2 && <ComplianceDashboard />}
          {activeTab === 3 && <DataProtectionDashboard />}
        </Box>

        <DemoControls onRefresh={() => setRefresh(refresh + 1)} />
      </Container>

      <style>
        {`
          @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
          }
        `}
      </style>
    </Box>
  );
}

export default Dashboard;