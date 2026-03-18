import { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Checkbox,
  LinearProgress,
  Divider,
  Paper,
  Grid,
} from '@mui/material';
import {
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Security as SecurityIcon,
  Timeline as TimelineIcon,
  LocationOn as LocationIcon,
  Cancel as CancelIcon,
} from '@mui/icons-material';
import { API_BASE_URL } from '../config';

function AlertDetailModal({ open, onClose, alert }) {
  const [scenarioDetails, setScenarioDetails] = useState(null);
  const [scenarioProgress, setScenarioProgress] = useState(null);
  const [checkedActions, setCheckedActions] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (open && alert?.scenario_id) {
      fetchScenarioDetails();
      // Poll for progress updates
      const interval = setInterval(fetchScenarioProgress, 2000);
      return () => clearInterval(interval);
    }
  }, [open, alert]);

  const fetchScenarioDetails = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/scenario-details/${alert.scenario_id}`);
      const data = await response.json();
      setScenarioDetails(data);
      setCheckedActions([]);
    } catch (error) {
      console.error('Failed to fetch scenario details:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchScenarioProgress = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/scenario-progress`);
      const data = await response.json();
      if (data.scenario_id === alert?.scenario_id) {
        setScenarioProgress(data);
      }
    } catch (error) {
      console.error('Failed to fetch scenario progress:', error);
    }
  };

  const handleActionToggle = (index) => {
    setCheckedActions(prev =>
      prev.includes(index)
        ? prev.filter(i => i !== index)
        : [...prev, index]
    );
  };

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff9800',
      medium: '#ff9800',
      low: '#4caf50',
    };
    return colors[severity] || '#757575';
  };

  const getSeverityIcon = (severity) => {
    if (severity === 'critical' || severity === 'high') {
      return <CancelIcon />;
    }
    return <WarningIcon />;
  };

  if (!alert) return null;

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: {
          bgcolor: '#FFFFFF',
          border: '2px solid #FFD700',
        },
      }}
    >
      <DialogTitle
        sx={{
          bgcolor: getSeverityColor(alert.severity),
          color: 'white',
          display: 'flex',
          alignItems: 'center',
          gap: 2,
        }}
      >
        {getSeverityIcon(alert.severity)}
        <Box>
          <Typography variant="h6" component="div">
            {alert.severity?.toUpperCase()} ALERT
          </Typography>
          <Typography variant="body2">
            {scenarioDetails?.name || alert.scenario_name || alert.description}
          </Typography>
        </Box>
      </DialogTitle>

      <DialogContent sx={{ mt: 2 }}>
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
            <Typography>Loading scenario details...</Typography>
          </Box>
        ) : scenarioDetails ? (
          <Box>
            {/* Alert Information */}
            <Paper sx={{ p: 2, mb: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Alert Type
                  </Typography>
                  <Typography variant="body1" color="text.primary">{alert.type || 'Unknown'}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Detected
                  </Typography>
                  <Typography variant="body1" color="text.primary">
                    {new Date(alert.timestamp).toLocaleString()}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Threat Level
                  </Typography>
                  <Chip
                    label={scenarioDetails.threat_level?.toUpperCase()}
                    size="small"
                    sx={{
                      bgcolor: getSeverityColor(scenarioDetails.threat_level),
                      color: 'white',
                    }}
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Attack Vector
                  </Typography>
                  <Typography variant="body1" color="text.primary">{scenarioDetails.attack_vector}</Typography>
                </Grid>
              </Grid>
            </Paper>

            {/* Affected Systems */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }} color="text.primary">
                <LocationIcon sx={{ color: '#FFD700' }} />
                Affected Systems
              </Typography>
              <Paper sx={{ p: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
                {scenarioDetails.affected_systems?.map((system, index) => (
                  <Chip
                    key={index}
                    label={system}
                    size="small"
                    sx={{ m: 0.5, bgcolor: '#FFD700', color: '#1A1A1A', fontWeight: 600 }}
                  />
                ))}
              </Paper>
            </Box>

            {/* Attack Indicators */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }} color="text.primary">
                <WarningIcon sx={{ color: '#ff9800' }} />
                Attack Indicators
              </Typography>
              <Paper sx={{ p: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
                <List dense>
                  {scenarioDetails.indicators?.map((indicator, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <CheckCircleIcon sx={{ color: '#ff9800' }} />
                      </ListItemIcon>
                      <ListItemText primary={indicator} primaryTypographyProps={{ color: 'text.primary' }} />
                    </ListItem>
                  ))}
                </List>
              </Paper>
            </Box>

            {/* Recommended Actions */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }} color="text.primary">
                <SecurityIcon sx={{ color: '#4caf50' }} />
                Recommended Actions
              </Typography>
              <Paper sx={{ p: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
                <List>
                  {scenarioDetails.recommended_actions?.map((action, index) => (
                    <ListItem key={index} dense>
                      <ListItemIcon>
                        <Checkbox
                          edge="start"
                          checked={checkedActions.includes(index)}
                          onChange={() => handleActionToggle(index)}
                          sx={{
                            color: '#4caf50',
                            '&.Mui-checked': {
                              color: '#4caf50',
                            },
                          }}
                        />
                      </ListItemIcon>
                      <ListItemText
                        primary={action}
                        primaryTypographyProps={{ color: 'text.primary' }}
                        sx={{
                          textDecoration: checkedActions.includes(index) ? 'line-through' : 'none',
                          opacity: checkedActions.includes(index) ? 0.6 : 1,
                        }}
                      />
                    </ListItem>
                  ))}
                </List>
                <Box sx={{ mt: 1 }}>
                  <Typography variant="caption" color="text.secondary">
                    Progress: {checkedActions.length} of {scenarioDetails.recommended_actions?.length || 0} actions completed
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={(checkedActions.length / (scenarioDetails.recommended_actions?.length || 1)) * 100}
                    sx={{
                      mt: 1,
                      bgcolor: 'rgba(76, 175, 80, 0.2)',
                      '& .MuiLinearProgress-bar': {
                        bgcolor: '#4caf50',
                      },
                    }}
                  />
                </Box>
              </Paper>
            </Box>

            {/* Attack Timeline */}
            {scenarioProgress && (
              <Box sx={{ mb: 2 }}>
                <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }} color="text.primary">
                  <TimelineIcon sx={{ color: '#00bcd4' }} />
                  Attack Timeline
                </Typography>
                <Paper sx={{ p: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
                  <Box sx={{ mb: 2 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2" color="text.primary">
                        Progress: {Math.round(scenarioProgress.progress_percent)}%
                      </Typography>
                      <Typography variant="body2" color="text.primary">
                        {Math.round(scenarioProgress.elapsed_seconds)}s / {scenarioProgress.total_duration}s
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={scenarioProgress.progress_percent}
                      sx={{
                        height: 8,
                        borderRadius: 4,
                        bgcolor: 'rgba(0, 188, 212, 0.2)',
                        '& .MuiLinearProgress-bar': {
                          bgcolor: '#00bcd4',
                        },
                      }}
                    />
                  </Box>

                  {scenarioProgress.current_event && (
                    <Box sx={{ mt: 2, p: 1.5, bgcolor: '#E3F2FD', borderRadius: 1, border: '1px solid #00bcd4' }}>
                      <Typography variant="body2" sx={{ fontWeight: 'bold', color: '#00bcd4' }}>
                        → {scenarioProgress.current_event.event}
                      </Typography>
                    </Box>
                  )}

                  <Divider sx={{ my: 2 }} />

                  <List dense>
                    {scenarioDetails.timeline?.map((event, index) => (
                      <ListItem
                        key={index}
                        sx={{
                          opacity: scenarioProgress.elapsed_seconds >= event.time ? 1 : 0.4,
                        }}
                      >
                        <ListItemIcon>
                          <CheckCircleIcon
                            sx={{
                              color: scenarioProgress.elapsed_seconds >= event.time ? '#00bcd4' : '#555',
                            }}
                          />
                        </ListItemIcon>
                        <ListItemText
                          primary={`${event.time}s - ${event.event}`}
                          primaryTypographyProps={{
                            sx: {
                              fontWeight: scenarioProgress.current_event?.time === event.time ? 'bold' : 'normal',
                            },
                          }}
                        />
                      </ListItem>
                    ))}
                  </List>
                </Paper>
              </Box>
            )}

            {/* Description */}
            <Paper sx={{ p: 2, bgcolor: '#FFF9E6', border: '1px solid #E0E0E0' }}>
              <Typography variant="body2" color="text.primary">
                {scenarioDetails.description}
              </Typography>
            </Paper>
          </Box>
        ) : (
          <Box sx={{ p: 3, textAlign: 'center' }}>
            <Typography color="text.secondary">
              No detailed scenario information available for this alert.
            </Typography>
          </Box>
        )}
      </DialogContent>

      <DialogActions sx={{ p: 2 }}>
        <Button onClick={onClose} variant="contained" color="primary">
          Close
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export default AlertDetailModal;
