
import { useState } from "react";
import {
  Clock, MapPin, Bike, Sparkles, Package,
  CloudSun, Gauge, Star, CalendarDays,
  ArrowRight, CheckCircle2, LoaderCircle
} from "lucide-react";
import { predictDelivery } from "../services/api";

const initialForm = {
  rider_id: 105,
  restaurant_id: 205,
  order_timestamp: new Date().toISOString().slice(0, 19),
  distance_km: 5.5,
  rider_rating: 4.5,
  active_orders: 2,
  festival_period: 0,
  weather: "Clear",
  traffic_level: "Medium",
  vehicle_type: "Bike",
  city_zone: "Central",
};

function Field({ label, icon: Icon, children }) {
  return (
    <label className="modern-field">
      <span className="modern-field-label">
        {Icon && <Icon size={15} />}
        {label}
      </span>
      {children}
    </label>
  );
}

export default function PredictDelivery() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: [
        "rider_id", "restaurant_id", "distance_km",
        "rider_rating", "active_orders", "festival_period",
      ].includes(name) ? Number(value) : value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const prediction = await predictDelivery(form);
      setResult(prediction);
    } catch (err) {
  console.error("Prediction Error:", err);
  setError(
    err.response?.data?.detail ||
    err.message ||
    "Unable to predict."
  );
} finally {
      setLoading(false);
    }
  };

  return (
    <div className="prediction-page modern-prediction">

      <div className="prediction-heading">
        <div>
          <div className="eyebrow">INTELLIGENT LOGISTICS</div>
          <h1>Delivery Prediction</h1>
          <p>Estimate delivery time with machine learning intelligence.</p>
        </div>

        <div className="ai-status">
          <span className="ai-status-dot" />
          AI MODEL READY
        </div>
      </div>

      <div className="prediction-layout modern-layout">

        <form className="panel modern-form" onSubmit={handleSubmit}>

          <div className="form-title-row">
            <div className="form-title-icon">
              <Package size={21} />
            </div>
            <div>
              <h3>Order Details</h3>
              <p>Configure the delivery parameters below.</p>
            </div>
          </div>

          <div className="form-section">
            <h4>01 / ORDER INFORMATION</h4>

            <div className="modern-grid">
              <Field label="Rider ID">
                <input type="number" name="rider_id"
                  value={form.rider_id} onChange={handleChange} required />
              </Field>

              <Field label="Restaurant ID">
                <input type="number" name="restaurant_id"
                  value={form.restaurant_id} onChange={handleChange} required />
              </Field>

              <Field label="Delivery Distance" icon={MapPin}>
                <div className="input-with-unit">
                  <input type="number" name="distance_km" min="0" step="0.1"
                    value={form.distance_km} onChange={handleChange} required />
                  <span>KM</span>
                </div>
              </Field>

              <Field label="Order Timestamp" icon={CalendarDays}>
                <input type="datetime-local" name="order_timestamp"
                  value={form.order_timestamp.slice(0, 16)}
                  onChange={handleChange} required />
              </Field>
            </div>
          </div>

          <div className="form-section">
            <h4>02 / RIDER INFORMATION</h4>

            <div className="modern-grid">
              <Field label="Rider Rating" icon={Star}>
                <input type="number" name="rider_rating" min="0" max="5"
                  step="0.1" value={form.rider_rating}
                  onChange={handleChange} required />
              </Field>

              <Field label="Active Orders" icon={Package}>
                <input type="number" name="active_orders" min="0"
                  value={form.active_orders}
                  onChange={handleChange} required />
              </Field>
            </div>
          </div>

          <div className="form-section">
            <h4>03 / DELIVERY CONDITIONS</h4>

            <div className="modern-grid">
              <Field label="Weather" icon={CloudSun}>
                <select name="weather" value={form.weather} onChange={handleChange}>
                  {["Clear", "Cloudy", "Rainy", "Stormy"].map(v =>
                    <option key={v} value={v}>{v}</option>
                  )}
                </select>
              </Field>

              <Field label="Traffic Level" icon={Gauge}>
                <select name="traffic_level" value={form.traffic_level}
                  onChange={handleChange}>
                  {["Low", "Medium", "High"].map(v =>
                    <option key={v} value={v}>{v}</option>
                  )}
                </select>
              </Field>

              <Field label="Vehicle Type" icon={Bike}>
                <select name="vehicle_type" value={form.vehicle_type}
                  onChange={handleChange}>
                  {["Bike", "Scooter", "Bicycle", "Car"].map(v =>
                    <option key={v} value={v}>{v}</option>
                  )}
                </select>
              </Field>

              <Field label="City Zone" icon={MapPin}>
                <select name="city_zone" value={form.city_zone}
                  onChange={handleChange}>
                  {["Central", "North", "South", "East", "West"].map(v =>
                    <option key={v} value={v}>{v}</option>
                  )}
                </select>
              </Field>
            </div>
          </div>

          <label className="festival-toggle">
            <input type="checkbox"
              checked={form.festival_period === 1}
              onChange={e => setForm({
                ...form,
                festival_period: e.target.checked ? 1 : 0
              })}
            />
            <span className="festival-copy">
              <strong>Festival Period</strong>
              <small>Enable if the order falls during a festival period.</small>
            </span>
          </label>

          <button className="modern-predict-button" type="submit" disabled={loading}>
            {loading
              ? <><LoaderCircle className="spin" size={19} /> Processing prediction...</>
              : <><Sparkles size={19} /> Generate Prediction <ArrowRight size={18} /></>
            }
          </button>

          {error && <div className="modern-error">{error}</div>}
        </form>

        <div className="prediction-side">

          <div className="result-hero">
            <div className="result-hero-top">
              <div>
                <span className="result-label">PREDICTION OUTPUT</span>
                <h3>Estimated Delivery</h3>
              </div>
              <div className="result-clock"><Clock size={22} /></div>
            </div>

            {loading ? (
              <div className="result-placeholder">
                <LoaderCircle className="spin" size={32} />
                <p>Analyzing delivery parameters...</p>
              </div>
            ) : result ? (
              <div className="result-value">
                <h1>
                  {Number(result.predicted_delivery_time_min).toFixed(1)}
                  <span> min</span>
                </h1>
                <div className="result-success">
                  <CheckCircle2 size={16} /> Prediction generated
                </div>
                <p>{result.model_name}</p>
              </div>
            ) : (
              <div className="result-placeholder">
                <div className="result-illustration">
                  <Bike size={42} />
                </div>
                <h2>Ready to predict?</h2>
                <p>Enter your order details and generate an estimated delivery time.</p>
              </div>
            )}
          </div>

          <div className="panel model-card">
            <div className="model-card-heading">
              <div className="model-icon"><Sparkles size={18} /></div>
              <div>
                <h3>Prediction Engine</h3>
                <p>Machine learning model</p>
              </div>
            </div>

            <div className="model-card-row">
              <span>Algorithm</span>
              <strong>XGBoost</strong>
            </div>
            <div className="model-card-row">
              <span>Model version</span>
              <strong>2.0.0</strong>
            </div>
            <div className="model-card-row">
              <span>Validation MAE</span>
              <strong>6.62 min</strong>
            </div>
            <div className="model-card-row">
              <span>Historical features</span>
              <strong>SQL Enhanced</strong>
            </div>
          </div>

          <div className="prediction-tip">
            <Sparkles size={17} />
            <p>Predictions use order details and historical rider and restaurant delivery patterns.</p>
          </div>

        </div>
      </div>
    </div>
  );
}
