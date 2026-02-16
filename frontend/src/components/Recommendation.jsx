import { useState, useEffect } from 'react';
import axios from 'axios';

export default function Recommendation() {
  const [recommendation, setRecommendation] = useState(null);
  const [altDetails, setAltDetails] = useState([]);
  
  const productId = 1; 

  useEffect(() => {
    const fetchRecs = async () => {
      try {
        const recRes = await axios.get(`http://localhost:8000/recommendations/${productId}`);
        setRecommendation(recRes.data);

        const altIds = recRes.data.suggested_alternatives;
        const detailPromises = altIds.map(id => 
          axios.get(`http://localhost:8000/vendors/${id}/risk-summary`)
        );
        
        const detailsRes = await Promise.all(detailPromises);
        setAltDetails(detailsRes.map(res => res.data));

      } catch (error) {
        console.error("Error fetching recommendations:", error);
      }
    };

    fetchRecs();
  }, [productId]);

  if (!recommendation) return <div>Loading recommendations...</div>;

  return (
    <div>
      <h2 className="page-title">Smart Vendor Recommendation</h2>
      
      <div className="rec-header">
        <div className="rec-header-item">
          <p className="label">Product ID</p>
          <p className="val">P{(recommendation.product_id).toString().padStart(3, '0')}</p>
        </div>
        <div className="rec-header-item">
          <p className="label">Current Vendor</p>
          <p className="val">V{(recommendation.current_vendor).toString().padStart(3, '0')}</p>
        </div>
        <div className="rec-header-item">
           <span className="badge badge-high">High Risk</span>
        </div>
      </div>

      <h3 style={{ marginBottom: '16px' }}>Suggested Alternatives</h3>
      
      <div className="rec-grid">
        {altDetails.map((vendor, index) => (
          <div key={vendor.vendor_id} className={`rec-card ${index === 0 ? 'primary' : ''}`}>
            <h4>{index === 0 ? '#1 Recommended' : `#${index + 1} Alternative`}</h4>
            
            <div className="rec-card-details">
              <p><strong>Vendor ID:</strong> V{(vendor.vendor_id).toString().padStart(3, '0')}</p>
              <p>Risk Score: {vendor.risk_score.toFixed(0)}</p>
              <p>Delay %: {(vendor.delay_rate * 100).toFixed(0)}%</p>
              <p>Accuracy: {(vendor.accuracy_rate * 100).toFixed(0)}%</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}