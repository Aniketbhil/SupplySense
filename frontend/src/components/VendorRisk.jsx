import { useState, useEffect } from 'react';
import axios from 'axios';

export default function VendorRisk() {
  const [vendors, setVendors] = useState([]);

  useEffect(() => {
    axios.get('http://localhost:8000/vendors/risk-summary')
      .then(res => setVendors(res.data))
      .catch(err => console.error(err));
  }, []);

  const getBadgeClass = (level) => {
    switch (level) {
      case 'High': return 'badge-high';
      case 'Medium': return 'badge-medium';
      case 'Low': return 'badge-low';
      default: return 'badge-gray';
    }
  };

  return (
    <div>
      <h2 className="page-title">Vendor Risk Dashboard</h2>
      
      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th>Vendor ID</th>
              <th>Risk Score</th>
              <th>Risk Level</th>
              <th>Delay %</th>
              <th>Accuracy %</th>
              <th>Price Variance %</th>
            </tr>
          </thead>
          <tbody>
            {vendors.map((v) => (
              <tr key={v.vendor_id}>
                <td>V{(v.vendor_id).toString().padStart(3, '0')}</td>
                <td>{v.risk_score.toFixed(0)}</td>
                <td>
                  <span className={`badge ${getBadgeClass(v.risk_level)}`}>
                    {v.risk_level}
                  </span>
                </td>
                <td>{(v.delay_rate * 100).toFixed(0)}%</td>
                <td>{(v.accuracy_rate * 100).toFixed(0)}%</td>
                <td>{(v.price_variance * 100).toFixed(0)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}