import { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Chip,
  Divider,
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material';
import {
  Lock as LockIcon,
  VpnKey as KeyIcon,
  Shield as ShieldIcon,
  Storage as StorageIcon,
  Warning as WarningIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { API_BASE_URL } from '../config';

function DataProtectionDashboard() {
  const [encryptionStatus, setEncryptionStatus] = useState({
    databases_encrypted: 18,
    total_databases: 20,
    encryption_rate: 90,
    certificates_expiring: 2,
  });

  const [certificates, setCertificates] = useState([
    { id: 1, name: 'api.bpcl.com', type: 'SSL/TLS', expires: '2024-12-15', status: 'valid', daysLeft: 180 },
    { id: 2, name: 'scada.bpcl.com', type: 'SSL/TLS', expires: '2024-08-20', status: 'expiring', daysLeft: 45 },
    { id: 3, name: 'portal.bpcl.com', type: 'SSL/TLS', expires: '2024-07-10', status: 'expiring', daysLeft: 15 },
    { id: 4, name: 'mobile.bpcl.com', type: 'SSL/TLS', expires: '2025-03-22', status: 'valid', daysLeft: 280 },
  ]);

  const [dataAccessAlerts, setDataAccessAlerts] = useState([
    {
      id: 1,
      user: 'admin@bpcl.com',
      resource: 'Customer Database',
      action: 'Mass Export',
      severity: 'high',
      timestamp: new Date().toISOString(),
    },
    {
      id: 2,
      user: 'analyst@bpcl.com',
      resource: 'Financial Records',
      action: 'Unusual Access Time',
      severity: 'medium',
      timestamp: new Date(Date.now() - 300000).toISOString(),
    },
    {
      id: 3,
      user: 'contractor@external.com',
      resource: 'SCADA Configuration',
      action: 'Unauthorized Access Attempt',
      severity: 'critical',
      timestamp: new Date(Date.now() - 600000).toISOString(),
    },
  ]);

  const encryptionByType = [
    { type: 'Database', encrypted: 18, unencrypted: 2 },
    { type: 'Files', encrypted: 450, unencrypted: 25 },
    { type: 'Backups', encrypted: 95, unencrypted: 5 },
    { type: 'Communications', encrypted: 88, unencrypted: 12 },
  ];

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff9800',
      medium: '#ffeb3b',
      low: '#4caf50',
      valid: '#4caf50',
      expiring: '#ff9800',
      expired: '#f44336',
    };
    return colors[severity] || '#999';
  };

  const getCertStatusIcon = (status) => {
    if (status === 'valid') return <CheckIcon sx={{ color: '#4caf50' }} />;
    if (status === 'expiring') return <WarningIcon sx={{ color: '#ff9800' }} />;
    return <WarningIcon sx={{ color: '#f44336' }} />;
  };

  useEffect(() => {
    const fetchDataProtectionData = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/data-protection`);
        const data = await response.json();
        setEncryptionStatus(data.encryption || encryptionStatus);
        setCertificates(data.certificates || certificates);
      } catch {
        console.log('Using mock data protection data');
      }
    };

    fetchDataProtectionData();
    const interval = setInterval(fetchDataProtectionData, 8000);
    return () => clearInterval(interval);
  }, []);

  return (
    <Box>
      <Grid container spacing={3}>
        {/* Encryption Metrics */}
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #4caf50' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <LockIcon sx={{ fontSize: 40, color: '#4caf50', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">
                    {encryptionStatus.encryption_rate}%
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Encryption Rate
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #2196f3' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <StorageIcon sx={{ fontSize: 40, color: '#2196f3', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">
                    {encryptionStatus.databases_encrypted}/{encryptionStatus.total_databases}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Encrypted DBs
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #ff9800' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <KeyIcon sx={{ fontSize: 40, color: '#ff9800', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">
                    {encryptionStatus.certificates_expiring}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Certs Expiring Soon
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #9c27b0' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <ShieldIcon sx={{ fontSize: 40, color: '#9c27b0', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">
                    {dataAccessAlerts.length}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Access Alerts
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Encryption Status Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              Encryption Coverage by Type
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={encryptionByType}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="encrypted" fill="#4caf50" name="Encrypted" />
                <Bar dataKey="unencrypted" fill="#f44336" name="Unencrypted" />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Certificate Status */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              SSL/TLS Certificate Status
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Domain</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Expires</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Status</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Days Left</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {certificates.map((cert) => (
                    <TableRow key={cert.id} sx={{ '&:hover': { bgcolor: '#FFF9E6' } }}>
                      <TableCell sx={{ color: 'text.primary' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          {getCertStatusIcon(cert.status)}
                          {cert.name}
                        </Box>
                      </TableCell>
                      <TableCell sx={{ color: 'text.secondary' }}>{cert.expires}</TableCell>
                      <TableCell>
                        <Chip
                          label={cert.status.toUpperCase()}
                          size="small"
                          sx={{
                            bgcolor: getSeverityColor(cert.status),
                            color: '#fff',
                            fontWeight: 'bold',
                          }}
                        />
                      </TableCell>
                      <TableCell sx={{ color: 'text.primary' }}>{cert.daysLeft} days</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>

        {/* Data Access Alerts */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              Sensitive Data Access Alerts
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <List>
              {dataAccessAlerts.map((alert) => (
                <ListItem
                  key={alert.id}
                  sx={{
                    mb: 2,
                    bgcolor: '#FFF9E6',
                    borderRadius: 1,
                    borderLeft: `4px solid ${getSeverityColor(alert.severity)}`,
                  }}
                >
                  <ListItemText
                    primary={
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                        <WarningIcon sx={{ color: getSeverityColor(alert.severity) }} />
                        <Typography variant="subtitle1" color="text.primary" sx={{ fontWeight: 600 }}>
                          {alert.action}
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
                      <Box>
                        <Typography variant="body2" color="text.primary">
                          User: <strong>{alert.user}</strong> • Resource: <strong>{alert.resource}</strong>
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {new Date(alert.timestamp).toLocaleString()}
                        </Typography>
                      </Box>
                    }
                  />
                </ListItem>
              ))}
            </List>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default DataProtectionDashboard;
