
import { useEffect, useState } from "react";
import { RefreshCw, Clock, Package, Truck, Database } from "lucide-react";
import API from "../services/api";

function History() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await API.get("/history?limit=50");
      setPredictions(response.data.predictions || []);
    } catch (err) {
      console.error("History Error:", err);
      setError(
        err.response?.data?.detail ||
        "Unable to load prediction history."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const averageTime = predictions.length
    ? predictions.reduce(
        (sum, item) =>
          sum + Number(item.predicted_delivery_time_min),
        0
      ) / predictions.length
    : 0;

  return (
    <div className="history-page">

      <div className="history-header">
        <div>
          <span className="history-eyebrow">
            INTELLIGENT LOGISTICS
          </span>
          <h1>Prediction History</h1>
          <p>
            Track and review previously generated delivery predictions.
          </p>
        </div>

        <button
          className="history-refresh"
          onClick={fetchHistory}
          disabled={loading}
        >
          <RefreshCw size={17} />
          {loading ? "Loading..." : "Refresh"}
        </button>
      </div>

      <div className="history-stats">

        <div className="history-stat-card">
          <div className="history-stat-icon">
            <Package size={21} />
          </div>
          <span>Total Predictions</span>
          <h2>{predictions.length}</h2>
          <small>Stored in PostgreSQL</small>
        </div>

        <div className="history-stat-card">
          <div className="history-stat-icon">
            <Clock size={21} />
          </div>
          <span>Average Predicted Time</span>
          <h2>{averageTime.toFixed(2)} min</h2>
          <small>Across loaded predictions</small>
        </div>

        <div className="history-stat-card">
          <div className="history-stat-icon">
            <Database size={21} />
          </div>
          <span>Prediction Model</span>
          <h2>XGBoost</h2>
          <small>SQL Enhanced · v2.0.0</small>
        </div>

      </div>

      <div className="history-table-card">

        <div className="history-table-header">
          <div>
            <h2>Recent Predictions</h2>
            <p>Latest delivery time estimates</p>
          </div>

          <span className="history-count">
            {predictions.length} Records
          </span>
        </div>

        {loading ? (
          <div className="history-message">
            Loading prediction history...
          </div>
        ) : error ? (
          <div className="history-message history-error">
            {error}
          </div>
        ) : predictions.length === 0 ? (
          <div className="history-message">
            <Truck size={32} />
            <h3>No predictions yet</h3>
            <p>Generate your first delivery prediction.</p>
          </div>
        ) : (

          <div className="history-table-wrapper">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Prediction ID</th>
                  <th>Rider</th>
                  <th>Restaurant</th>
                  <th>Distance</th>
                  <th>Predicted Time</th>
                  <th>Model</th>
                  <th>Created At</th>
                </tr>
              </thead>

              <tbody>
                {predictions.map((item) => (
                  <tr key={item.id}>
                    <td className="history-id">
                      #{item.id}
                    </td>

                    <td>{item.rider_id}</td>

                    <td>{item.restaurant_id}</td>

                    <td>
                      {item.distance_km != null
                        ? `${item.distance_km} km`
                        : "—"}
                    </td>

                    <td>
                      <span className="prediction-time">
                        {Number(
                          item.predicted_delivery_time_min
                        ).toFixed(2)} min
                      </span>
                    </td>

                    <td>
                      <span className="model-badge">
                        v{item.model_version}
                      </span>
                    </td>

                    <td>
                      {new Date(item.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

        )}

      </div>

    </div>
  );
}

export default History;
    