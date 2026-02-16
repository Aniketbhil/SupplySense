import { useState, useEffect } from 'react';
import axios from 'axios';

export default function InventoryRisk() {
  const [inventory, setInventory] = useState([]);

  useEffect(() => {
    axios.get('http://localhost:8000/inventory/risk-dashboard')
      .then(res => setInventory(res.data))
      .catch(err => console.error(err));
  }, []);

  const highRiskCount = inventory.filter(i => i.inventory_risk_level === 'High').length;

  return (
    <div>
      <h2 className="page-title">Inventory Risk Dashboard</h2>
      
      {highRiskCount > 0 && (
        <div className="alert-item alert-red" style={{ marginBottom: '24px', display: 'inline-block' }}>
          <strong>⚠️ {highRiskCount} Products at High Stockout Risk</strong>
        </div>
      )}

      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Product ID</th>
              <th>Current Stock</th>
              <th>Days Until Stockout</th>
              <th>Vendor Lead Time</th>
              <th>Risk Level</th>
            </tr>
          </thead>
          <tbody>
            {inventory.map((item) => (
              <tr key={item.product_id}>
                <td>P{(item.product_id).toString().padStart(3, '0')}</td>
                <td>{item.current_stock}</td>
                <td>{item.days_until_stockout ? item.days_until_stockout.toFixed(0) : 'N/A'}</td>
                <td>{item.vendor_lead_time}</td>
                <td>
                  <span className={`badge ${
                    item.inventory_risk_level === 'High' ? 'badge-high' :
                    item.inventory_risk_level === 'Medium' ? 'badge-medium' :
                    'badge-low'
                  }`}>
                    {item.inventory_risk_level}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}