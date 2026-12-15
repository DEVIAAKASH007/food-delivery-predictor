
import { useState } from "react";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import PredictDelivery from "./pages/PredictDelivery";
import History from "./pages/History";
import Analytics from "./pages/Analytics";

import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  return (
    <div className="app-layout">

      {/* Sidebar Navigation */}
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      {/* Main Content */}
      <main className="main-content">

        {/* Dashboard */}
        {activePage === "Dashboard" && (
          <Dashboard />
        )}

        {/* Predict Delivery */}
        {activePage === "Predict Delivery" && (
          <PredictDelivery />
        )}

        {/* Prediction History */}
        {activePage === "History" && (
          <History />
        )}

        {/* Analytics Dashboard */}
        {activePage === "Analytics" && (
          <Analytics />
        )}

        {/* Settings */}
        {activePage === "Settings" && (
          <div className="coming-soon">
            <h2>Settings</h2>
            <p>Settings section is coming soon.</p>
          </div>
        )}

      </main>

    </div>
  );
}

export default App;
