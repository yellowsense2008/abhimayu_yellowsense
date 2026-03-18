import { Grid, Paper, Typography, Box } from '@mui/material';
import WarningIcon from '@mui/icons-material/Warning';
import SecurityIcon from '@mui/icons-material/Security';
import DashboardIcon from '@mui/icons-material/Dashboard';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';

function MetricsCards({ metrics }) {
  const cards = [
    {
      title: 'Total Alerts Today',
      value: metrics.total_alerts,
      icon: <WarningIcon sx={{ fontSize: 40 }} />,
      color: '#2196f3',
    },
    {
      title: 'Critical Threats',
      value: metrics.critical_threats,
      icon: <SecurityIcon sx={{ fontSize: 40 }} />,
      color: '#f44336',
    },
    {
      title: 'Systems Monitored',
      value: metrics.systems_monitored,
      icon: <DashboardIcon sx={{ fontSize: 40 }} />,
      color: '#4caf50',
    },
    {
      title: 'Detection Rate',
      value: `${metrics.detection_rate}%`,
      icon: <TrendingUpIcon sx={{ fontSize: 40 }} />,
      color: '#ff9800',
    },
  ];

  return (
    <Grid container spacing={3}>
      {cards.map((card, index) => (
        <Grid item xs={12} sm={6} md={3} key={index}>
          <Paper
            sx={{
              p: 3,
              display: 'flex',
              flexDirection: 'column',
              height: 140,
              bgcolor: '#FFFFFF',
              borderLeft: `4px solid ${card.color}`,
              boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
              transition: 'transform 0.2s, boxShadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: '0 4px 16px rgba(0,0,0,0.15)',
              },
            }}
          >
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="h6" color="text.secondary" sx={{ fontWeight: 600 }}>
                {card.title}
              </Typography>
              <Box sx={{ color: card.color }}>{card.icon}</Box>
            </Box>
            <Typography variant="h3" component="div" color="text.primary" sx={{ fontWeight: 'bold' }}>
              {card.value}
            </Typography>
          </Paper>
        </Grid>
      ))}
    </Grid>
  );
}

export default MetricsCards;