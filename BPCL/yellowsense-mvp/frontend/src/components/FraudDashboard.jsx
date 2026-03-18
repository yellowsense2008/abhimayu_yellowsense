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
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Avatar,
} from '@mui/material';
import {
  LocalGasStation as FuelIcon,
  CreditCard as PaymentIcon,
  CardGiftcard as LoyaltyIcon,
  Warning as WarningIcon,
  TrendingUp as TrendingIcon,
  Psychology as AIIcon,
  Shield as ShieldIcon,
  Fingerprint as FingerprintIcon,
  LocationOn as LocationIcon,
  Block as BlockIcon,
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  ExpandMore as ExpandMoreIcon,
  Sensors as SensorsIcon,
  Cloud as CloudIcon,
  Lock as LockIcon,
  VpnKey as VpnIcon,
} from '@mui/icons-material';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, RadialBarChart, RadialBar } from 'recharts';
import { API_BASE_URL } from '../config';

function FraudDashboard() {
  const [fraudData, setFraudData] = useState({
    fuel_pump_alerts: 3,
    payment_anomalies: 5,
    loyalty_fraud: 2,
    total_transactions: 12450,
    fraud_rate: 0.08,
  });

  // Fuel Pump IoT Monitoring
  const [fuelPumpData, setFuelPumpData] = useState([
    { id: 'Pump-03', station: 'Mumbai #42', status: 'anomaly', mlScore: 92, issue: 'Dispensing 12% less than calibrated', geofence: 'OK', iot: 'Connected' },
    { id: 'Pump-17', station: 'Delhi #15', status: 'anomaly', mlScore: 88, issue: 'Flow rate manipulation detected', geofence: 'ALERT', iot: 'Connected' },
    { id: 'Pump-42', station: 'Bangalore #78', status: 'normal', mlScore: 15, issue: 'Normal operation', geofence: 'OK', iot: 'Connected' },
  ]);

  // Payment Fraud with AI Scoring
  const [paymentTransactions, setPaymentTransactions] = useState([
    {
      id: 'TXN-8923',
      card: '****1234',
      amount: 25000,
      location: 'Mumbai',
      riskScore: 95,
      status: 'BLOCKED',
      biometrics: 'FAILED',
      deviceAttestation: 'COMPROMISED',
      tokenized: true,
      secure3D: false
    },
    {
      id: 'TXN-8924',
      card: '****5678',
      amount: 600,
      location: 'Delhi',
      riskScore: 22,
      status: 'APPROVED',
      biometrics: 'PASSED',
      deviceAttestation: 'VERIFIED',
      tokenized: true,
      secure3D: true
    },
    {
      id: 'TXN-8925',
      card: '****9012',
      amount: 15000,
      location: 'Chennai',
      riskScore: 78,
      status: 'REVIEW',
      biometrics: 'SUSPICIOUS',
      deviceAttestation: 'UNVERIFIED',
      tokenized: false,
      secure3D: false
    },
  ]);

  // Loyalty Fraud Detection
  const [loyaltyAccounts, setLoyaltyAccounts] = useState([
    {
      account: 'PC-78923',
      points: 50000,
      riskScore: 88,
      mfaEnabled: false,
      deviceFingerprint: '3 devices (Russia, India, USA)',
      ipReputation: 'VPN/Proxy Detected',
      graphAnalysis: 'Part of fraud ring (12 accounts)',
      dailyRedemptions: '5/1 limit exceeded'
    },
    {
      account: 'SF-12456',
      points: 2000,
      riskScore: 15,
      mfaEnabled: true,
      deviceFingerprint: '1 device (India)',
      ipReputation: 'Clean',
      graphAnalysis: 'No connections',
      dailyRedemptions: '0/1'
    },
  ]);

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#f44336',
      high: '#ff9800',
      medium: '#ffeb3b',
      low: '#4caf50',
    };
    return colors[severity] || '#999';
  };

  const getRiskColor = (score) => {
    if (score >= 80) return '#f44336'; // Critical
    if (score >= 50) return '#ff9800'; // High
    if (score >= 30) return '#ffeb3b'; // Medium
    return '#4caf50'; // Low
  };

  const getStatusColor = (status) => {
    if (status === 'BLOCKED' || status === 'anomaly') return '#f44336';
    if (status === 'REVIEW' || status === 'ALERT') return '#ff9800';
    if (status === 'APPROVED' || status === 'normal' || status === 'OK') return '#4caf50';
    return '#999';
  };

  useEffect(() => {
    const fetchFraudData = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/fraud-data`);
        const data = await response.json();
        setFraudData(data);
      } catch {
        console.log('Using mock fraud data');
      }
    };

    fetchFraudData();
    const interval = setInterval(fetchFraudData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <Box>
      <Grid container spacing={3}>
        {/* Summary Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #f44336', height: '100%' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <FuelIcon sx={{ fontSize: 40, color: '#f44336', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">{fraudData.fuel_pump_alerts}</Typography>
                  <Typography variant="body2" color="text.secondary">Fuel Pump Alerts</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #ff9800', height: '100%' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <PaymentIcon sx={{ fontSize: 40, color: '#ff9800', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">{fraudData.payment_anomalies}</Typography>
                  <Typography variant="body2" color="text.secondary">Payment Anomalies</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #ffeb3b', height: '100%' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <LoyaltyIcon sx={{ fontSize: 40, color: '#FFD700', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">{fraudData.loyalty_fraud}</Typography>
                  <Typography variant="body2" color="text.secondary">Loyalty Fraud</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #4caf50', height: '100%' }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <TrendingIcon sx={{ fontSize: 40, color: '#4caf50', mr: 2 }} />
                <Box>
                  <Typography variant="h4" color="text.primary">{fraudData.fraud_rate}%</Typography>
                  <Typography variant="body2" color="text.secondary">Fraud Rate</Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* FUEL PUMP FRAUD DETECTION */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <FuelIcon sx={{ fontSize: 32, color: '#f44336', mr: 2 }} />
              <Typography variant="h5" color="text.primary" sx={{ fontWeight: 600 }}>
                Fuel Pump Fraud Detection - AI/ML & IoT Monitoring
              </Typography>
            </Box>
            <Divider sx={{ mb: 3 }} />

            {fuelPumpData.map((pump, index) => (
              <Accordion key={index} sx={{ mb: 2, bgcolor: '#FFF9E6', '&:before': { display: 'none' } }}>
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2 }}>
                    <Chip
                      label={pump.status.toUpperCase()}
                      sx={{
                        bgcolor: getStatusColor(pump.status),
                        color: '#fff',
                        fontWeight: 'bold'
                      }}
                    />
                    <Typography variant="subtitle1" color="text.primary" sx={{ fontWeight: 600 }}>
                      {pump.id} - {pump.station}
                    </Typography>
                    <Box sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 2 }}>
                      <Chip icon={<AIIcon />} label={`AI Score: ${pump.mlScore}`} size="small" />
                      <Chip icon={<SensorsIcon />} label={pump.iot} size="small" color="success" />
                    </Box>
                  </Box>
                </AccordionSummary>
                <AccordionDetails>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={6}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          🤖 AI/ML Anomaly Detection
                        </Typography>
                        <Typography variant="body2" color="text.primary" sx={{ mb: 1 }}>
                          <strong>ML Confidence:</strong> {pump.mlScore}% fraud probability
                        </Typography>
                        <Typography variant="body2" color="text.primary" sx={{ mb: 1 }}>
                          <strong>Issue Detected:</strong> {pump.issue}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Model: Random Forest + LSTM | Last trained: 2024-06-10
                        </Typography>
                      </Paper>
                    </Grid>

                    <Grid item xs={12} md={6}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          📍 Geofencing & IoT Security
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          <LocationIcon sx={{ fontSize: 20, color: getStatusColor(pump.geofence) }} />
                          <Typography variant="body2" color="text.primary">
                            Geofence Status: <strong>{pump.geofence}</strong>
                          </Typography>
                        </Box>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          <CloudIcon sx={{ fontSize: 20, color: '#4caf50' }} />
                          <Typography variant="body2" color="text.primary">
                            IoT Cloud: <strong>Encrypted AES-256</strong>
                          </Typography>
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          Last heartbeat: 2 seconds ago | Sensor integrity: ✓
                        </Typography>
                      </Paper>
                    </Grid>
                  </Grid>
                </AccordionDetails>
              </Accordion>
            ))}
          </Paper>
        </Grid>

        {/* PAYMENT FRAUD DETECTION */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <PaymentIcon sx={{ fontSize: 32, color: '#ff9800', mr: 2 }} />
              <Typography variant="h5" color="text.primary" sx={{ fontWeight: 600 }}>
                Payment Fraud Detection - AI Risk Scoring & Biometrics
              </Typography>
            </Box>
            <Divider sx={{ mb: 3 }} />

            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ bgcolor: '#FFD700' }}>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Transaction</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Card</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Amount</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>AI Risk Score</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Biometrics</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Device</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Security</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: '#1A1A1A' }}>Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {paymentTransactions.map((txn) => (
                    <TableRow key={txn.id} sx={{ '&:hover': { bgcolor: '#FFF9E6' } }}>
                      <TableCell sx={{ color: 'text.primary' }}>{txn.id}</TableCell>
                      <TableCell sx={{ color: 'text.primary' }}>
                        {txn.tokenized ? <LockIcon sx={{ fontSize: 16, color: '#4caf50' }} /> : <ErrorIcon sx={{ fontSize: 16, color: '#f44336' }} />}
                        {' '}{txn.card}
                      </TableCell>
                      <TableCell sx={{ color: 'text.primary' }}>₹{txn.amount.toLocaleString()}</TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Box sx={{ width: 50 }}>
                            <LinearProgress
                              variant="determinate"
                              value={txn.riskScore}
                              sx={{
                                height: 8,
                                borderRadius: 4,
                                bgcolor: '#E0E0E0',
                                '& .MuiLinearProgress-bar': {
                                  bgcolor: getRiskColor(txn.riskScore)
                                }
                              }}
                            />
                          </Box>
                          <Typography variant="caption" color="text.primary" sx={{ fontWeight: 'bold' }}>
                            {txn.riskScore}
                          </Typography>
                        </Box>
                      </TableCell>
                      <TableCell>
                        <Chip
                          icon={<FingerprintIcon />}
                          label={txn.biometrics}
                          size="small"
                          sx={{
                            bgcolor: txn.biometrics === 'PASSED' ? '#4caf50' : '#f44336',
                            color: '#fff'
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          icon={<ShieldIcon />}
                          label={txn.deviceAttestation}
                          size="small"
                          sx={{
                            bgcolor: txn.deviceAttestation === 'VERIFIED' ? '#4caf50' : '#f44336',
                            color: '#fff'
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', gap: 0.5 }}>
                          {txn.tokenized && <Chip label="Token" size="small" color="success" />}
                          {txn.secure3D && <Chip label="3DS" size="small" color="info" />}
                        </Box>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={txn.status}
                          size="small"
                          sx={{
                            bgcolor: getStatusColor(txn.status),
                            color: '#fff',
                            fontWeight: 'bold'
                          }}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>

        {/* LOYALTY FRAUD DETECTION */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <LoyaltyIcon sx={{ fontSize: 32, color: '#FFD700', mr: 2 }} />
              <Typography variant="h5" color="text.primary" sx={{ fontWeight: 600 }}>
                Loyalty Fraud Detection - Advanced Security Controls
              </Typography>
            </Box>
            <Divider sx={{ mb: 3 }} />

            {loyaltyAccounts.map((account, index) => (
              <Accordion key={index} sx={{ mb: 2, bgcolor: '#FFF9E6', '&:before': { display: 'none' } }}>
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Box sx={{ display: 'flex', alignItems: 'center', width: '100%', gap: 2 }}>
                    <Typography variant="subtitle1" color="text.primary" sx={{ fontWeight: 600 }}>
                      {account.account} - {account.points.toLocaleString()} Points
                    </Typography>
                    <Chip
                      label={`Risk: ${account.riskScore}`}
                      sx={{
                        bgcolor: getRiskColor(account.riskScore),
                        color: '#fff',
                        fontWeight: 'bold'
                      }}
                    />
                    <Box sx={{ ml: 'auto' }}>
                      {account.mfaEnabled ? (
                        <Chip icon={<CheckIcon />} label="MFA Enabled" size="small" color="success" />
                      ) : (
                        <Chip icon={<ErrorIcon />} label="No MFA" size="small" color="error" />
                      )}
                    </Box>
                  </Box>
                </AccordionSummary>
                <AccordionDetails>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={4}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          🔐 Multi-Factor Authentication
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          {account.mfaEnabled ? (
                            <CheckIcon sx={{ color: '#4caf50' }} />
                          ) : (
                            <ErrorIcon sx={{ color: '#f44336' }} />
                          )}
                          <Typography variant="body2" color="text.primary">
                            <strong>Status:</strong> {account.mfaEnabled ? 'Enabled' : 'Disabled'}
                          </Typography>
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          Required for redemptions &gt; ₹5,000
                        </Typography>
                      </Paper>
                    </Grid>

                    <Grid item xs={12} md={4}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          📱 Device Fingerprinting
                        </Typography>
                        <Typography variant="body2" color="text.primary" sx={{ mb: 1 }}>
                          <FingerprintIcon sx={{ fontSize: 16, verticalAlign: 'middle' }} /> {account.deviceFingerprint}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Tracking device behavior patterns
                        </Typography>
                      </Paper>
                    </Grid>

                    <Grid item xs={12} md={4}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          🌐 IP Reputation Check
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          {account.ipReputation.includes('VPN') ? (
                            <VpnIcon sx={{ color: '#f44336' }} />
                          ) : (
                            <CheckIcon sx={{ color: '#4caf50' }} />
                          )}
                          <Typography variant="body2" color="text.primary">
                            {account.ipReputation}
                          </Typography>
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          Blocking VPNs, proxies, Tor exits
                        </Typography>
                      </Paper>
                    </Grid>

                    <Grid item xs={12} md={6}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          🕸️ Graph Analytics - Fraud Ring Detection
                        </Typography>
                        <Typography variant="body2" color="text.primary" sx={{ mb: 1 }}>
                          <strong>{account.graphAnalysis}</strong>
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Identifying connected accounts using AI graph networks
                        </Typography>
                      </Paper>
                    </Grid>

                    <Grid item xs={12} md={6}>
                      <Paper sx={{ p: 2, bgcolor: '#fff', border: '1px solid #E0E0E0' }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          ⏰ Time-Based Restrictions
                        </Typography>
                        <Typography variant="body2" color="text.primary" sx={{ mb: 1 }}>
                          <strong>Daily Redemptions:</strong> {account.dailyRedemptions}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Rate limiting: Max 1 redemption per day
                        </Typography>
                      </Paper>
                    </Grid>
                  </Grid>
                </AccordionDetails>
              </Accordion>
            ))}
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default FraudDashboard;
