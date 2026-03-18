import { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  LinearProgress,
  Divider,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import {
  CheckCircle as CheckIcon,
  Warning as WarningIcon,
  Error as ErrorIcon,
  Assessment as AssessmentIcon,
} from '@mui/icons-material';
import { API_BASE_URL } from '../config';

function ComplianceDashboard() {
  const [complianceScores, setComplianceScores] = useState([
    { standard: 'IEC 62443', score: 92, status: 'compliant', description: 'Industrial Cybersecurity' },
    { standard: 'ISO 27001', score: 88, status: 'compliant', description: 'Information Security Management' },
    { standard: 'NERC CIP', score: 85, status: 'compliant', description: 'Critical Infrastructure Protection' },
    { standard: 'CERT-In Guidelines', score: 78, status: 'partial', description: 'Indian Cyber Security Standards' },
    { standard: 'NIST CSF', score: 90, status: 'compliant', description: 'Cybersecurity Framework' },
  ]);

  const [riskAreas, setRiskAreas] = useState([
    { area: 'Access Control', risk: 'Low', score: 95, color: '#4caf50' },
    { area: 'Network Security', risk: 'Medium', score: 75, color: '#ff9800' },
    { area: 'Incident Response', risk: 'Low', score: 90, color: '#4caf50' },
    { area: 'Data Protection', risk: 'Medium', score: 70, color: '#ff9800' },
    { area: 'Physical Security', risk: 'Low', score: 88, color: '#4caf50' },
    { area: 'Patch Management', risk: 'High', score: 60, color: '#f44336' },
  ]);

  const [recentAudits, setRecentAudits] = useState([
    { id: 1, audit: 'Quarterly Security Audit', date: '2024-06-15', status: 'Passed', findings: 3 },
    { id: 2, audit: 'SCADA System Review', date: '2024-06-01', status: 'Passed', findings: 5 },
    { id: 3, audit: 'Access Control Audit', date: '2024-05-20', status: 'Failed', findings: 12 },
  ]);

  const getScoreColor = (score) => {
    if (score >= 90) return '#4caf50';
    if (score >= 75) return '#ff9800';
    return '#f44336';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'compliant':
        return <CheckIcon sx={{ color: '#4caf50' }} />;
      case 'partial':
        return <WarningIcon sx={{ color: '#ff9800' }} />;
      case 'non-compliant':
        return <ErrorIcon sx={{ color: '#f44336' }} />;
      default:
        return null;
    }
  };

  const getAuditStatusColor = (status) => {
    return status === 'Passed' ? '#4caf50' : '#f44336';
  };

  useEffect(() => {
    const fetchComplianceData = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/compliance-data`);
        const data = await response.json();
        setComplianceScores(data.scores || complianceScores);
        setRiskAreas(data.risks || riskAreas);
      } catch {
        console.log('Using mock compliance data');
      }
    };

    fetchComplianceData();
    const interval = setInterval(fetchComplianceData, 10000);
    return () => clearInterval(interval);
  }, []);

  const overallCompliance = Math.round(
    complianceScores.reduce((sum, item) => sum + item.score, 0) / complianceScores.length
  );

  return (
    <Box>
      <Grid container spacing={3}>
        {/* Overall Compliance Score */}
        <Grid item xs={12} md={4}>
          <Card sx={{ bgcolor: '#FFF9E6', borderLeft: '4px solid #4caf50', height: '100%' }}>
            <CardContent>
              <Box sx={{ textAlign: 'center' }}>
                <AssessmentIcon sx={{ fontSize: 60, color: '#4caf50', mb: 2 }} />
                <Typography variant="h2" color="text.primary" sx={{ fontWeight: 'bold' }}>
                  {overallCompliance}%
                </Typography>
                <Typography variant="h6" color="text.secondary" sx={{ mt: 1 }}>
                  Overall Compliance Score
                </Typography>
                <LinearProgress
                  variant="determinate"
                  value={overallCompliance}
                  sx={{
                    mt: 2,
                    height: 10,
                    borderRadius: 5,
                    bgcolor: '#E0E0E0',
                    '& .MuiLinearProgress-bar': {
                      bgcolor: getScoreColor(overallCompliance),
                    },
                  }}
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Compliance Standards */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper', height: '100%' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              Compliance Standards Overview
            </Typography>
            <Divider sx={{ mb: 2 }} />
            {complianceScores.map((item, index) => (
              <Box key={index} sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    {getStatusIcon(item.status)}
                    <Typography variant="subtitle1" color="text.primary" sx={{ fontWeight: 600 }}>
                      {item.standard}
                    </Typography>
                  </Box>
                  <Typography variant="h6" color="text.primary" sx={{ fontWeight: 'bold' }}>
                    {item.score}%
                  </Typography>
                </Box>
                <Typography variant="caption" color="text.secondary" sx={{ mb: 1, display: 'block' }}>
                  {item.description}
                </Typography>
                <LinearProgress
                  variant="determinate"
                  value={item.score}
                  sx={{
                    height: 8,
                    borderRadius: 4,
                    bgcolor: '#E0E0E0',
                    '& .MuiLinearProgress-bar': {
                      bgcolor: getScoreColor(item.score),
                    },
                  }}
                />
              </Box>
            ))}
          </Paper>
        </Grid>

        {/* Risk Heat Map */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              Risk Assessment by Area
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <Grid container spacing={2}>
              {riskAreas.map((area, index) => (
                <Grid item xs={6} key={index}>
                  <Card
                    sx={{
                      bgcolor: '#FFF9E6',
                      borderLeft: `4px solid ${area.color}`,
                      transition: 'transform 0.2s',
                      '&:hover': {
                        transform: 'scale(1.05)',
                      },
                    }}
                  >
                    <CardContent>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                        {area.area}
                      </Typography>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Chip
                          label={area.risk}
                          size="small"
                          sx={{
                            bgcolor: area.color,
                            color: '#fff',
                            fontWeight: 'bold',
                          }}
                        />
                        <Typography variant="h6" color="text.primary" sx={{ fontWeight: 'bold' }}>
                          {area.score}%
                        </Typography>
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          </Paper>
        </Grid>

        {/* Recent Audits */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, bgcolor: 'background.paper' }}>
            <Typography variant="h6" gutterBottom color="text.primary">
              Recent Security Audits
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Audit</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Date</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Status</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', color: 'text.primary' }}>Findings</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {recentAudits.map((audit) => (
                    <TableRow key={audit.id} sx={{ '&:hover': { bgcolor: '#FFF9E6' } }}>
                      <TableCell sx={{ color: 'text.primary' }}>{audit.audit}</TableCell>
                      <TableCell sx={{ color: 'text.secondary' }}>{audit.date}</TableCell>
                      <TableCell>
                        <Chip
                          label={audit.status}
                          size="small"
                          sx={{
                            bgcolor: getAuditStatusColor(audit.status),
                            color: '#fff',
                            fontWeight: 'bold',
                          }}
                        />
                      </TableCell>
                      <TableCell sx={{ color: 'text.primary' }}>{audit.findings}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default ComplianceDashboard;
