
import {
  LayoutDashboard,
  Clock,
  ChartNoAxesCombined,
  History,
  Settings,
  Truck,
} from "lucide-react";

const menuItems = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Predict Delivery", icon: Clock },
  { name: "Analytics", icon: ChartNoAxesCombined },
  { name: "History", icon: History },
];

export default function Sidebar({ activePage, setActivePage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <Truck size={28} />
        <span>DeliveryAI</span>
      </div>

      <p className="menu-label">MAIN MENU</p>

      <nav>
        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={`nav-item ${
                activePage === item.name ? "active" : ""
              }`}
              onClick={() => setActivePage(item.name)}
            >
              <Icon size={19} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-bottom">
        <button className="nav-item">
          <Settings size={19} />
          <span>Settings</span>
        </button>
        <p>Food Delivery Predictor v1.0</p>
      </div>
    </aside>
  );
}
