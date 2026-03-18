import { Paper, Typography, Button, Box, Divider } from '@mui/material';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import RestartAltIcon from '@mui/icons-material/RestartAlt';
import { API_BASE_URL } from '../config';

function DemoControls({ onRefresh }) {
  const triggerScenario = async (scenario) => {
    try {
      await fetch(`${API_BASE_URL}/api/trigger-scenario/${scenario}`, {
        method: 'POST',
      });
      onRefresh();
    } catch {
      console.log('Backend not connected');
    }
  };

  const resetDemo = async () => {
    try {
      await fetch(`${API_BASE_URL}/api/reset`, {
        method: 'POST',
      });
      onRefresh();
    } catch {
      console.log('Backend not connected');
    }
  };

  return (
    <Paper sx={{ p: 3, mt: 3, bgcolor: '#1a2332' }}>
      <Typography variant="h6" gutterBottom>
        Demo Controls (Presenter Only)
      </Typography>
      <Divider sx={{ mb: 2 }} />
      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
        <Button
          variant="contained"
          color="error"
          startIcon={<PlayArrowIcon />}
          onClick={() => triggerScenario('1')}
        >
          Trigger PLC Attack
        </Button>
        <Button
          variant="contained"
          color="warning"
          startIcon={<PlayArrowIcon />}
          onClick={() => triggerScenario('2')}
        >
          Trigger Login Anomaly
        </Button>
        <Button
          variant="contained"
          color="error"
          startIcon={<PlayArrowIcon />}
          onClick={() => triggerScenario('3')}
        >
          Trigger Sensor Bypass
        </Button>
        <Button
          variant="contained"
          sx={{ bgcolor: '#d32f2f', '&:hover': { bgcolor: '#b71c1c' } }}
          startIcon={<PlayArrowIcon />}
          onClick={() => triggerScenario('4')}
        >
          Coordinated Attack
        </Button>
        <Button
          variant="outlined"
          startIcon={<RestartAltIcon />}
          onClick={resetDemo}
        >
          Reset Demo
        </Button>
      </Box>
    </Paper>
  );
}

export default DemoControls;