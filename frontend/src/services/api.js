
import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const predictDelivery = async (orderData) => {
  const response = await API.post("/predict", orderData);
  return response.data;
};

export const checkHealth = async () => {
  const response = await API.get("/health");
  return response.data;
};

export default API;
