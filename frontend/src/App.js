import React, { useState } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/common/Sidebar';
import Header from './components/common/Header';
import DashboardPage from './pages/DashboardPage';
import FleetPage from './pages/FleetPage';
import TripsPage from './pages/TripsPage';
import DriversPage from './pages/DriversPage';
import FinancialPage from './pages/FinancialPage';
import CRMPage from './pages/CRMPage';
import PipelinePage from './pages/PipelinePage';
import ShipmentsPage from './pages/ShipmentsPage';
import CompliancePage from './pages/CompliancePage';
import AIAssistantPage from './pages/AIAssistantPage';

const pageNames = {
  '/': 'Dashboard',
  '/fleet': 'Fleet Management',
  '/fleet/trips': 'Trip Management',
  '/fleet/drivers': 'Driver Management',
  '/financial': 'Financial Overview',
  '/crm': 'Client Management',
  '/crm/pipeline': 'Sales Pipeline',
  '/shipments': 'Shipment Orders',
  '/compliance': 'Compliance & Border',
  '/ai': 'AI Assistant',
};

export default function App() {
  const [currentPath, setCurrentPath] = useState(window.location.pathname);

  return (
    <div className="app-layout">
      <Sidebar currentPath={currentPath} onNavigate={setCurrentPath} />
      <div className="main-content">
        <Header title={pageNames[currentPath] || 'LogiTrack Americas'} />
        <div className="page-content">
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/fleet" element={<FleetPage />} />
            <Route path="/fleet/trips" element={<TripsPage />} />
            <Route path="/fleet/drivers" element={<DriversPage />} />
            <Route path="/financial" element={<FinancialPage />} />
            <Route path="/crm" element={<CRMPage />} />
            <Route path="/crm/pipeline" element={<PipelinePage />} />
            <Route path="/shipments" element={<ShipmentsPage />} />
            <Route path="/compliance" element={<CompliancePage />} />
            <Route path="/ai" element={<AIAssistantPage />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </div>
      </div>
    </div>
  );
}
