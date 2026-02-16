import { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

export default function Dashboard() {
  const [stats, setStats] = useState({ total: 0, high: 0, medium: 0, low: 0 });
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [vendorRes, inventoryRes] = await Promise.all([
          axios.get(`${API_BASE}/vendors/risk-summary`),
          axios.get(`${API_BASE}/inventory/risk-dashboard`)
        ]);

        const vendors = vendorRes.data;
        const inventory = inventoryRes.data;

        const high = vendors.filter(v => v.risk_level === 'High').length;
        const medium = vendors.filter(v => v.risk_level === 'Medium').length;
        const low = vendors.filter(v => v.risk_level === 'Low').length;

        setStats({ total: vendors.length, high, medium, low });

        const recentAlerts = [];
        if (high > 0) recentAlerts.push({ text: `⚠️ ${high} vendors are currently High Risk`, type: 'alert-red' });
        
        const stockouts = inventory.filter(i => i.inventory_risk_level === 'High').length;
        if (stockouts > 0) recentAlerts.push({ text: `📦 ${stockouts} products nearing stockout`, type: 'alert-orange' });
        
        if (recentAlerts.length === 0) {
            recentAlerts.push({ text: "No immediate alerts. System stable.", type: 'alert-gray' });
        }
        
        setAlerts(recentAlerts);
      } catch (error) {
        console.error("Error fetching dashboard data:", error);
      }
    };
    fetchData();
  }, []);

  return (
    <div>
      <h2 className="page-title">Dashboard Overview</h2>
      
      <div className="dashboard-grid">
        <div className="stat-card bg-cyan">
          <h4>Total Vendors</h4>
          <p className="count">{stats.total}</p>
          <p className="subtitle">Active suppliers</p>
        </div>
        <div className="stat-card bg-red">
          <h4>High Risk Vendors</h4>
          <p className="count">{stats.high}</p>
          <p className="subtitle">Immediate attention</p>
        </div>
        <div className="stat-card bg-orange">
          <h4>Medium Risk</h4>
          <p className="count">{stats.medium}</p>
          <p className="subtitle">Monitor closely</p>
        </div>
        <div className="stat-card bg-green">
          <h4>Low Risk</h4>
          <p className="count">{stats.low}</p>
          <p className="subtitle">Stable vendors</p>
        </div>
      </div>

      <h3>Recent Alerts</h3>
      <div className="alert-list">
        {alerts.map((alert, idx) => (
          <div key={idx} className={`alert-item ${alert.type}`}>
            {alert.text}
          </div>
        ))}
      </div>
    </div>
  );
}