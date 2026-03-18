import { useState, useEffect } from 'react';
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
  Badge,
} from '@mui/material';
import NotificationsActiveIcon from '@mui/icons-material/NotificationsActive';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import ErrorOutlineIcon from '@mui/icons-material/ErrorOutline';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import ClearIcon from '@mui/icons-material/Clear';

function AlertFeed({ alerts, onClearAlert }) {
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    setUnreadCount(alerts.length);
  }, [alerts]);

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff9800',
      medium: '#ffeb3b',
      low: '#4caf50',
    };
    return colors[severity] || '#999';
  };

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return <ErrorOutlineIcon sx={{ color: '#f44336' }} />;
      case 'high':
        return <WarningAmberIcon sx={{ color: '#ff9800' }} />;
      case 'medium':
        return <WarningAmberIcon sx={{ color: '#ffeb3b' }} />;
      case 'low':
        return <InfoOutlinedIcon sx={{ color: '#4caf50' }} />;
      default:
        return <InfoOutlinedIcon />;
    }
  };

  const getAlertTypeLabel = (type) => {
    const labels = {
      plc_manipulation: 'PLC Attack',
      sensor_bypass: 'Sensor Bypass',
      login_anomaly: 'Login Threat',
      coordinated_attack: 'Coordinated Attack',
    };
    return labels[type] || type;
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`;
    return date.toLocaleDateString();
  };

  return (
    <Paper
      sx={{
        p: 3,
        height: 600,
        display: 'flex',
        flexDirection: 'column',
        bgcolor: 'background.paper',
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
        <Badge badgeContent={unreadCount} color="error" sx={{ mr: 2 }}>
          <NotificationsActiveIcon sx={{ fontSize: 30, color: '#FFD700' }} />
        </Badge>
        <Typography variant="h5" component="div" sx={{ flexGrow: 1 }}>
          Active Threat Alerts
        </Typography>
      </Box>

      <Divider sx={{ mb: 2 }} />

      {alerts.length === 0 ? (
        <Box
          sx={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            flexGrow: 1,
            color: 'text.secondary',
          }}
        >
          <NotificationsActiveIcon sx={{ fontSize: 60, mb: 2, opacity: 0.3 }} />
          <Typography variant="h6">No Active Threats</Typography>
          <Typography variant="body2">All systems operating normally</Typography>
        </Box>
      ) : (
        <List sx={{ flexGrow: 1, overflow: 'auto' }}>
          {alerts.map((alert) => (
            <ListItem
              key={alert.id}
              sx={{
                mb: 2,
                bgcolor: 'rgba(255, 255, 255, 0.05)',
                borderRadius: 2,
                borderLeft: `5px solid ${getSeverityColor(alert.severity)}`,
                transition: 'all 0.3s ease',
                '&:hover': {
                  bgcolor: 'rgba(255, 255, 255, 0.08)',
                  transform: 'translateX(5px)',
                },
              }}
            >
              <Box sx={{ mr: 2, mt: 1, alignSelf: 'flex-start' }}>
                {getSeverityIcon(alert.severity)}
              </Box>

              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                    <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                      {alert.description}
                    </Typography>
                  </Box>
                }
                secondary={
                  <Box>
                    <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
                      <Chip
                        label={alert.severity.toUpperCase()}
                        size="small"
                        sx={{
                          bgcolor: getSeverityColor(alert.severity),
                          color: '#fff',
                          fontWeight: 'bold',
                          fontSize: '0.7rem',
                        }}
                      />
                      <Chip
                        label={getAlertTypeLabel(alert.type)}
                        size="small"
                        variant="outlined"
                        sx={{
                          borderColor: getSeverityColor(alert.severity),
                          color: getSeverityColor(alert.severity),
                          fontSize: '0.7rem',
                        }}
                      />
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                      <strong>System:</strong> {alert.affected_system}
                    </Typography>
                    <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
                      {formatTimestamp(alert.timestamp)}
                    </Typography>
                  </Box>
                }
              />

              {onClearAlert && (
                <IconButton
                  size="small"
                  onClick={() => onClearAlert(alert.id)}
                  sx={{
                    alignSelf: 'flex-start',
                    '&:hover': { bgcolor: 'rgba(255, 255, 255, 0.1)' },
                  }}
                >
                  <ClearIcon fontSize="small" />
                </IconButton>
              )}
            </ListItem>
          ))}
        </List>
      )}

      {alerts.length > 0 && (
        <Box sx={{ mt: 2, textAlign: 'center' }}>
          <Typography variant="caption" color="text.secondary">
            Showing {alerts.length} active threat{alerts.length !== 1 ? 's' : ''}
          </Typography>
        </Box>
      )}
    </Paper>
  );
}

export default AlertFeed;