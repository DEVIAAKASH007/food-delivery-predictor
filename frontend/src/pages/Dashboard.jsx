
import {
  Package,
  Clock,
  TrendingUp,
  Activity,
  ArrowUpRight,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const weeklyData = [
  { day: "Mon", orders: 120 },
  { day: "Tue", orders: 150 },
  { day: "Wed", orders: 180 },
  { day: "Thu", orders: 140 },
  { day: "Fri", orders: 210 },
  { day: "Sat", orders: 250 },
  { day: "Sun", orders: 190 },
];

const stats = [
  {
    title: "Total Orders",
    value: "500K",
    description: "Synthetic dataset",
    icon: Package,
  },
  {
    title: "Average Delivery",
    value: "41.2 min",
    description: "Dataset average",
    icon: Clock,
  },
  {
    title: "Model MAE",
    value: "6.62 min",
    description: "Validation performance",
    icon: TrendingUp,
  },
  {
    title: "Model Status",
    value: "Active",
    description: "XGBoost + SQL History",
    icon: Activity,
  },
];

export default function Dashboard() {
  return (
    <div className="dashboard">
      <div className="page-heading">
        <div>
          <h1>Dashboard Overview</h1>
          <p>Monitor your food delivery prediction system.</p>
        </div>

        <span className="date-label">December 2026</span>
      </div>

      <div className="stats-grid">
        {stats.map((stat) => {
          const Icon = stat.icon;

          return (
            <div className="stat-card" key={stat.title}>
              <div className="stat-top">
                <span>{stat.title}</span>
                <Icon size={21} />
              </div>

              <h2>{stat.value}</h2>
              <p>{stat.description}</p>
            </div>
          );
        })}
      </div>

      <div className="content-grid">
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h3>Weekly Order Overview</h3>
              <p>Illustrative order distribution</p>
            </div>
            <ArrowUpRight size={20} />
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weeklyData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="day" />
                <YAxis />
                <Tooltip />
                <Bar
                  dataKey="orders"
                  fill="#6366f1"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="panel model-panel">
          <h3>Model Information</h3>

          <div className="model-info">
            <span>Algorithm</span>
            <strong>XGBoost</strong>
          </div>

          <div className="model-info">
            <span>Model Version</span>
            <strong>2.0.0</strong>
          </div>

          <div className="model-info">
            <span>Validation MAE</span>
            <strong>6.62 min</strong>
          </div>

          <div className="model-info">
            <span>Validation RMSE</span>
            <strong>8.54 min</strong>
          </div>

          <div className="status-indicator">
            <span className="status-dot"></span>
            Model information
          </div>
        </div>
      </div>

      <div className="panel recent-panel">
        <h3>Getting Started</h3>
        <p>
          Use the Predict Delivery page to enter order details and
          estimate the expected delivery time using your trained
          machine learning model.
        </p>
      </div>
    </div>
  );
}
