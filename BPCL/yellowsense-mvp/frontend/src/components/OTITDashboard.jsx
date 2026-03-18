import { useState } from 'react';
import {
  Paper,
  Typography,
  Box,
  List,
  ListItem,
  ListItemText,
  Chip,
  Divider,
  IconButton,
  Tooltip,
  Grid,
} from '@mui/material';
import { Info as InfoIcon } from '@mui/icons-material';
import AlertDetailModal from './AlertDetailModal';
import OTDashboard from './OTDashboard';

function OTITDashboard({ alerts }) {
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [modalOpen, setModalOpen] = useState(false);

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff9800',
      medium: '#ffeb3b',
      low: '#4caf50',
    };
    return colors[severity] || '#999';
  };

  const handleAlertClick = (alert) => {
    setSelectedAlert(alert);
    setModalOpen(true);
  };

  const handleCloseModal = () => {
    setModalOpen(false);
    setSelectedAlert(null);
  };

  return (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <Paper sx={{ p: 3, height: 500, overflow: 'auto', bgcolor: 'background.paper' }}>
          <Typography variant="h5" gutterBottom color="text.primary">
            Real-time Security Alerts
          </Typography>
          <Divider sx={{ mb: 2 }} />

          {alerts.length === 0 ? (
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                height: '80%',
                color: 'text.secondary',
              }}
            >
              <Typography variant="h6">No alerts - All systems normal</Typography>
            </Box>
          ) : (
            <List>
              {alerts.map((alert) => (
                <ListItem
                  key={alert.id}
                  sx={{
                    mb: 2,
                    bgcolor: '#FFF9E6',
                    borderRadius: 1,
                    borderLeft: `4px solid ${getSeverityColor(alert.severity)}`,
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                    '&:hover': {
                      bgcolor: '#FFF3CC',
                      transform: 'translateX(4px)',
                    },
                  }}
                  onClick={() => handleAlertClick(alert)}
                >
                  <ListItemText
                    primary={
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography variant="subtitle1" color="text.primary">
                          {alert.description}
                        </Typography>
                        <Chip
                          label={alert.severity.toUpperCase()}
                          size="small"
                          sx={{
                            bgcolor: getSeverityColor(alert.severity),
                            color: '#fff',
                            fontWeight: 'bold',
                          }}
                        />
                      </Box>
                    }
                    secondary={
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="body2" color="text.secondary">
                          System: {alert.affected_system}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {new Date(alert.timestamp).toLocaleString()}
                        </Typography>
                      </Box>
                    }
                  />
                  <Tooltip title="View Details">
                    <IconButton
                      edge="end"
                      sx={{ color: '#FFD700' }}
                      onClick={(e) => {
                        e.stopPropagation();
                        handleAlertClick(alert);
                      }}
                    >
                      <InfoIcon />
                    </IconButton>
                  </Tooltip>
                </ListItem>
              ))}
            </List>
          )}

          <AlertDetailModal
            open={modalOpen}
            onClose={handleCloseModal}
            alert={selectedAlert}
          />
        </Paper>
      </Grid>

      <Grid item xs={12} md={6}>
        <OTDashboard />
      </Grid>
    </Grid>
  );
}

export default OTITDashboard;