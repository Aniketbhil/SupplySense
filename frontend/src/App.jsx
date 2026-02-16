import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import { LayoutDashboard, BarChart2, Package, ShieldAlert } from 'lucide-react';
import Dashboard from './components/Dashboard';
import VendorRisk from './components/VendorRisk';
import InventoryRisk from './components/InventoryRisk';
import Recommendation from './components/Recommendation';
import './App.css'; // Make sure this is imported!

function App() {
  return (
    <Router>
      <div className="app-container">
        {/* Sidebar */}
        <aside className="sidebar">
          <div className="sidebar-header">
            <div className="logo-placeholder"></div>
            <h1 className="app-title">SupplySense</h1>
          </div>
          
          <nav className="nav-menu">
            <NavItem to="/" icon={<LayoutDashboard size={20} />} label="Dashboard" />
            <NavItem to="/vendor-risk" icon={<BarChart2 size={20} />} label="Vendor Risk" />
            <NavItem to="/inventory-risk" icon={<Package size={20} />} label="Inventory Risk" />
            <NavItem to="/recommendations" icon={<ShieldAlert size={20} />} label="Recommendations" />
          </nav>
        </aside>

        {/* Main Content */}
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/vendor-risk" element={<VendorRisk />} />
            <Route path="/inventory-risk" element={<InventoryRisk />} />
            <Route path="/recommendations" element={<Recommendation />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

function NavItem({ to, icon, label }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
    >
      {icon}
      <span>{label}</span>
    </NavLink>
  );
}

export default App;