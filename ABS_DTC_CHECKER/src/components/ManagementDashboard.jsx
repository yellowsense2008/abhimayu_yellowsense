import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Line, Doughnut } from 'react-chartjs-2';
import { ArcElement } from 'chart.js';
import { Chart as ChartJS } from 'chart.js';

ChartJS.register(ArcElement);

function ManagementDashboard({ vehicleVariant, testResults }) {
  const [kpis, setKpis] = useState(null);
  const [trendData, setTrendData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    await delay(1500);

    // Simulate KPI data
    const kpiData = {
      testsToday: 247,
      passRate: 94.3,
      avgCycleTime: 8.7, // minutes
      throughput: 28.3, // tests per hour
      failedTests: 14,
      warningTests: 8,
      systemUptime: 99.2
    };
    setKpis(kpiData);

    // Generate trend data for the past 7 days
    const trends = {
      labels: ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Today'],
      passRate: [92.5, 93.8, 91.2, 94.1, 93.5, 92.9, 94.3],
      throughput: [245, 268, 252, 271, 264, 258, 247],
      avgCycleTime: [9.2, 8.9, 9.1, 8.7, 8.8, 8.9, 8.7]
    };
    setTrendData(trends);

    setIsLoading(false);
  };

  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const passRateChartData = {
    labels: ['Pass', 'Warning', 'Fail'],
    datasets: [
      {
        data: [
          kpis ? kpis.testsToday - kpis.failedTests - kpis.warningTests : 0,
          kpis ? kpis.warningTests : 0,
          kpis ? kpis.failedTests : 0
        ],
        backgroundColor: ['#00ff88', '#ffaa00', '#ff3366'],
        borderColor: ['#00ff88', '#ffaa00', '#ff3366'],
        borderWidth: 2
      }
    ]
  };

  const trendChartData = trendData ? {
    labels: trendData.labels,
    datasets: [
      {
        label: 'Pass Rate (%)',
        data: trendData.passRate,
        borderColor: '#00ff88',
        backgroundColor: 'rgba(0, 255, 136, 0.1)',
        borderWidth: 3,
        tension: 0.4,
        fill: true
      }
    ]
  } : null;

  const throughputChartData = trendData ? {
    labels: trendData.labels,
    datasets: [
      {
        label: 'Daily Tests',
        data: trendData.throughput,
        borderColor: '#00d4ff',
        backgroundColor: 'rgba(0, 212, 255, 0.1)',
        borderWidth: 3,
        tension: 0.4,
        fill: true
      }
    ]
  } : null;

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        labels: { color: '#e0e0e0' }
      }
    },
    scales: {
      x: {
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      },
      y: {
        ticks: { color: '#a0a0a0' },
        grid: { color: 'rgba(255, 255, 255, 0.1)' }
      }
    }
  };

  const doughnutOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'bottom',
        labels: { color: '#e0e0e0', font: { size: 12 } }
      }
    }
  };

  if (isLoading) {
    return (
      <div className="dashboard-loading">
        <motion.div
          className="loading-spinner"
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
        >
          ⟳
        </motion.div>
        <p>Loading dashboard data...</p>
      </div>
    );
  }

  return (
    <div className="management-dashboard-container">
      <div className="dashboard-header">
        <h2>📊 Management Dashboard</h2>
        <p>Real-time production metrics and quality KPIs</p>
      </div>

      <div className="kpi-grid">
        <motion.div
          className="kpi-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <div className="kpi-icon">🚗</div>
          <div className="kpi-value">{kpis.testsToday}</div>
          <div className="kpi-label">Tests Today</div>
          <div className="kpi-change positive">+12% vs yesterday</div>
        </motion.div>

        <motion.div
          className="kpi-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <div className="kpi-icon">✓</div>
          <div className="kpi-value">{kpis.passRate}%</div>
          <div className="kpi-label">Pass Rate</div>
          <div className="kpi-change positive">+1.4% vs avg</div>
        </motion.div>

        <motion.div
          className="kpi-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <div className="kpi-icon">⏱️</div>
          <div className="kpi-value">{kpis.avgCycleTime} min</div>
          <div className="kpi-label">Avg Cycle Time</div>
          <div className="kpi-change positive">-0.4 min vs target</div>
        </motion.div>

        <motion.div
          className="kpi-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <div className="kpi-icon">📈</div>
          <div className="kpi-value">{kpis.throughput}</div>
          <div className="kpi-label">Tests/Hour</div>
          <div className="kpi-change positive">+8% efficiency</div>
        </motion.div>

        <motion.div
          className="kpi-card alert"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <div className="kpi-icon">⚠️</div>
          <div className="kpi-value">{kpis.failedTests}</div>
          <div className="kpi-label">Failed Tests</div>
          <div className="kpi-change negative">Requires attention</div>
        </motion.div>

        <motion.div
          className="kpi-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <div className="kpi-icon">🔧</div>
          <div className="kpi-value">{kpis.systemUptime}%</div>
          <div className="kpi-label">System Uptime</div>
          <div className="kpi-change positive">Excellent</div>
        </motion.div>
      </div>

      <div className="charts-section">
        <motion.div
          className="chart-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
        >
          <h3>Test Results Distribution (Today)</h3>
          <div className="chart-wrapper-small">
            <Doughnut data={passRateChartData} options={doughnutOptions} />
          </div>
        </motion.div>

        <motion.div
          className="chart-card large"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.8 }}
        >
          <h3>Pass Rate Trend (7 Days)</h3>
          <div className="chart-wrapper-medium">
            {trendChartData && <Line data={trendChartData} options={chartOptions} />}
          </div>
        </motion.div>

        <motion.div
          className="chart-card large"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.9 }}
        >
          <h3>Daily Throughput (7 Days)</h3>
          <div className="chart-wrapper-medium">
            {throughputChartData && <Line data={throughputChartData} options={chartOptions} />}
          </div>
        </motion.div>
      </div>

      <div className="recent-failures">
        <h3>🔴 Recent Failed Tests</h3>
        <div className="failures-table">
          <div className="table-header">
            <span>Time</span>
            <span>Vehicle</span>
            <span>Failure Type</span>
            <span>Status</span>
          </div>
          {[
            { time: '14:23', vehicle: 'Dodge RAM 1500', type: 'Brake Pressure Drop', status: 'Under Repair' },
            { time: '13:47', vehicle: 'Fiat 500', type: 'Sensor Mismatch', status: 'Ticket Created' },
            { time: '12:15', vehicle: 'Jeep Compass', type: 'Response Time', status: 'Retesting' },
            { time: '11:02', vehicle: 'Peugeot 3008', type: 'Marginal Performance', status: 'Approved' }
          ].map((failure, index) => (
            <motion.div
              key={index}
              className="table-row"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 1 + index * 0.1 }}
            >
              <span>{failure.time}</span>
              <span>{failure.vehicle}</span>
              <span>{failure.type}</span>
              <span className="status-badge">{failure.status}</span>
            </motion.div>
          ))}
        </div>
      </div>

      <motion.div
        className="dashboard-footer"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.5 }}
      >
        <div className="footer-stats">
          <div className="stat-item">
            <span className="stat-icon">💰</span>
            <span className="stat-text">Estimated daily savings: $12,450</span>
          </div>
          <div className="stat-item">
            <span className="stat-icon">⚡</span>
            <span className="stat-text">3x faster than manual testing</span>
          </div>
          <div className="stat-item">
            <span className="stat-icon">🎯</span>
            <span className="stat-text">99.2% AI accuracy</span>
          </div>
          <div className="stat-item">
            <span className="stat-icon">🔒</span>
            <span className="stat-text">DPDP Act 2023 compliant</span>
          </div>
        </div>
      </motion.div>

      <motion.div
        className="demo-complete-banner"
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 2, type: 'spring' }}
      >
        <h2>🎉 Demo Complete!</h2>
        <p>You've experienced the full end-to-end workflow of the Dynamic ABS DTC Checker System</p>
        <div className="demo-actions">
          <button className="btn-primary">View Full Report</button>
          <button className="btn-secondary">Try Another VIN</button>
        </div>
      </motion.div>
    </div>
  );
}

export default ManagementDashboard;
