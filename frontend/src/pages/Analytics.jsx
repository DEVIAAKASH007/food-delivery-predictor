
import { useEffect, useState } from "react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  Legend
} from "recharts";

import {
  RefreshCw,
  Package,
  Clock,
  TrendingUp,
  MapPin,
  Bike,
  CloudRain,
  CalendarDays
} from "lucide-react";

import API from "../services/api";

const COLORS = [
  "#8b7cff",
  "#38bdf8",
  "#34d399",
  "#fbbf24",
  "#f87171"
];

const tooltipStyle = {
  background: "#1c1e24",
  border: "1px solid #444",
  borderRadius: "10px",
  color: "#fff"
};

function Analytics() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await API.get("/analytics");
      setAnalytics(response.data);

    } catch (err) {
      console.error("Analytics Error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to load analytics."
      );

    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="analytics-page">
        <p className="analytics-message">
          Loading analytics...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="analytics-page">
        <h1>Analytics Dashboard</h1>
        <p className="analytics-error">{error}</p>

        <button
          className="analytics-refresh"
          onClick={fetchAnalytics}
        >
          <RefreshCw size={16} />
          Retry
        </button>
      </div>
    );
  }

  const summary = analytics?.summary || {};

  const dailyTrends = analytics?.daily_trends || [];
  const vehicleBreakdown = analytics?.vehicle_breakdown || [];
  const distanceBreakdown = analytics?.distance_breakdown || [];

  const trafficBreakdown = analytics?.traffic_breakdown || [];
  const festivalBreakdown = analytics?.festival_breakdown || [];

  const formatDate = (value) => {
    if (!value) return "";

    const [year, month, day] = String(value)
      .split("-")
      .map(Number);

    return new Date(year, month - 1, day).toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short"
      }
    );
  };

  const hasComparisonData = (data) =>
    data.some(
      (item) => Number(item.total_predictions) > 0
    );

  return (
    <div className="analytics-page">

      {/* HEADER */}

      <div className="analytics-header">
        <div>
          <span className="analytics-eyebrow">
            INTELLIGENT LOGISTICS
          </span>

          <h1>Analytics Dashboard</h1>

          <p>
            Insights and trends from your delivery predictions.
          </p>
        </div>

        <button
          className="analytics-refresh"
          onClick={fetchAnalytics}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>


      {/* KPI CARDS */}

      <div className="analytics-stats">

        <div className="analytics-stat-card">
          <div className="analytics-stat-icon">
            <Package size={21} />
          </div>

          <span>Total Predictions</span>

          <h2>
            {Number(
              summary.total_predictions || 0
            ).toLocaleString()}
          </h2>

          <small>Stored prediction records</small>
        </div>


        <div className="analytics-stat-card">
          <div className="analytics-stat-icon">
            <Clock size={21} />
          </div>

          <span>Average Predicted Time</span>

          <h2>
            {summary.average_delivery_time ?? "—"} min
          </h2>

          <small>Average estimated delivery time</small>
        </div>


        <div className="analytics-stat-card">
          <div className="analytics-stat-icon">
            <TrendingUp size={21} />
          </div>

          <span>Maximum Predicted Time</span>

          <h2>
            {summary.maximum_delivery_time ?? "—"} min
          </h2>

          <small>Highest prediction in records</small>
        </div>


        <div className="analytics-stat-card">
          <div className="analytics-stat-icon">
            <MapPin size={21} />
          </div>

          <span>Average Distance</span>

          <h2>
            {summary.average_distance ?? "—"} km
          </h2>

          <small>Average delivery distance</small>
        </div>

      </div>


      {/* EXISTING ANALYTICS CHARTS */}

      <div className="analytics-chart-grid">

        {/* DAILY TRENDS */}

        <div className="analytics-chart-card analytics-wide">
          <div className="analytics-chart-header">
            <div>
              <h2>Daily Prediction Trends</h2>
              <p>Average predicted delivery time by date</p>
            </div>
          </div>

          {dailyTrends.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={dailyTrends}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#30323a"
                />

                <XAxis
                  dataKey="prediction_date"
                  tickFormatter={formatDate}
                  stroke="#94a3b8"
                />

                <YAxis stroke="#94a3b8" />

                <Tooltip
                  contentStyle={tooltipStyle}
                  labelFormatter={formatDate}
                />

                <Legend />

                <Line
                  type="monotone"
                  dataKey="average_delivery_time"
                  name="Average Delivery Time"
                  stroke="#8b7cff"
                  strokeWidth={3}
                  dot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No daily trend data available yet.
            </div>
          )}
        </div>


        {/* VEHICLE DISTRIBUTION */}

        <div className="analytics-chart-card">
          <div className="analytics-chart-header">
            <div>
              <h2>Vehicle Distribution</h2>
              <p>Predictions by vehicle type</p>
            </div>
          </div>

          {vehicleBreakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={vehicleBreakdown}
                  dataKey="total_predictions"
                  nameKey="vehicle_type"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  innerRadius={55}
                  paddingAngle={4}
                  label
                >
                  {vehicleBreakdown.map((entry, index) => (
                    <Cell
                      key={entry.vehicle_type || index}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>

                <Tooltip contentStyle={tooltipStyle} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No vehicle data available.
            </div>
          )}
        </div>


        {/* DISTANCE ANALYSIS */}

        <div className="analytics-chart-card">
          <div className="analytics-chart-header">
            <div>
              <h2>Distance Analysis</h2>
              <p>Average predicted time by distance</p>
            </div>
          </div>

          {distanceBreakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={distanceBreakdown}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#30323a"
                />

                <XAxis
                  dataKey="distance_range"
                  stroke="#94a3b8"
                />

                <YAxis stroke="#94a3b8" />

                <Tooltip contentStyle={tooltipStyle} />

                <Bar
                  dataKey="average_delivery_time"
                  name="Average Delivery Time"
                  fill="#38bdf8"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No distance data available.
            </div>
          )}
        </div>


        {/* VEHICLE COMPARISON */}

        <div className="analytics-chart-card analytics-wide">
          <div className="analytics-chart-header">
            <div>
              <h2>Vehicle Impact Analysis</h2>
              <p>
                Compare average predicted delivery time across vehicles
              </p>
            </div>
          </div>

          {vehicleBreakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={vehicleBreakdown}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#30323a"
                />

                <XAxis
                  dataKey="vehicle_type"
                  stroke="#94a3b8"
                />

                <YAxis stroke="#94a3b8" />

                <Tooltip contentStyle={tooltipStyle} />

                <Legend />

                <Bar
                  dataKey="average_delivery_time"
                  name="Average Predicted Time (min)"
                  fill="#8b7cff"
                  radius={[6, 6, 0, 0]}
                />

              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No vehicle comparison data available.
            </div>
          )}
        </div>


        {/* TRAFFIC COMPARISON */}

        <div className="analytics-chart-card">
          <div className="analytics-chart-header">
            <div>
              <h2>Traffic Impact Analysis</h2>
              <p>
                How traffic levels relate to predicted delivery time
              </p>
            </div>
          </div>

          {trafficBreakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={trafficBreakdown}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#30323a"
                />

                <XAxis
                  dataKey="traffic_level"
                  stroke="#94a3b8"
                />

                <YAxis stroke="#94a3b8" />

                <Tooltip contentStyle={tooltipStyle} />

                <Legend />

                <Bar
                  dataKey="average_delivery_time"
                  name="Average Predicted Time (min)"
                  fill="#38bdf8"
                  radius={[6, 6, 0, 0]}
                />

              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No traffic comparison data available.
            </div>
          )}
        </div>


        {/* FESTIVAL COMPARISON */}

        <div className="analytics-chart-card">
          <div className="analytics-chart-header">
            <div>
              <h2>Festival Impact Analysis</h2>
              <p>
                Festival vs non-festival predicted delivery times
              </p>
            </div>
          </div>

          {hasComparisonData(festivalBreakdown) ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={festivalBreakdown}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#30323a"
                />

                <XAxis
                  dataKey="festival_category"
                  stroke="#94a3b8"
                />

                <YAxis stroke="#94a3b8" />

                <Tooltip contentStyle={tooltipStyle} />

                <Legend />

                <Bar
                  dataKey="average_delivery_time"
                  name="Average Predicted Time (min)"
                  fill="#34d399"
                  radius={[6, 6, 0, 0]}
                />

              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No festival comparison data available yet.
            </div>
          )}
        </div>

      </div>


      {/* FOOTNOTE */}

      <p className="analytics-note">
        Analytics are based on generated predictions, not actual
        completed delivery outcomes. Comparisons show associations
        in prediction records, not causal effects. More varied
        prediction records are needed for meaningful comparisons.
        Daily trends cover the last seven calendar days.
      </p>

    </div>
  );
}

export default Analytics;
