import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Dashboard from './components/Dashboard';

const lightTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#FFD700', // YellowSense brand color
    },
    secondary: {
      main: '#FF9800',
    },
    background: {
      default: '#FFFEF0', // Very light yellow
      paper: '#FFFFFF', // White
    },
    text: {
      primary: '#1A1A1A', // Black text
      secondary: '#4A4A4A', // Dark gray
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
});

function App() {
  return (
    <ThemeProvider theme={lightTheme}>
      <CssBaseline />
      <Dashboard />
    </ThemeProvider>
  );
}

export default App;