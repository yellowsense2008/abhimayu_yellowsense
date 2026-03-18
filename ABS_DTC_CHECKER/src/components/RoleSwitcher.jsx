import React from 'react';
import { motion } from 'framer-motion';

const ROLES = [
  {
    id: 'operator',
    name: 'Operator',
    icon: '👷',
    description: 'Test execution & monitoring',
    color: '#00d4ff'
  },
  {
    id: 'engineer',
    name: 'Engineer',
    icon: '🔧',
    description: 'Analysis & troubleshooting',
    color: '#00ff88'
  },
  {
    id: 'manager',
    name: 'Manager',
    icon: '📊',
    description: 'Dashboard & reports',
    color: '#ffaa00'
  }
];

function RoleSwitcher({ currentRole, onRoleChange }) {
  return (
    <div className="role-switcher">
      <div className="role-switcher-label">Current Role:</div>
      <div className="role-buttons">
        {ROLES.map((role) => (
          <motion.button
            key={role.id}
            className={`role-button ${currentRole === role.id ? 'active' : ''}`}
            onClick={() => onRoleChange(role.id)}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            style={{
              borderColor: currentRole === role.id ? role.color : 'transparent'
            }}
          >
            <span className="role-icon">{role.icon}</span>
            <span className="role-name">{role.name}</span>
            <span className="role-desc">{role.description}</span>
          </motion.button>
        ))}
      </div>
    </div>
  );
}

export default RoleSwitcher;
