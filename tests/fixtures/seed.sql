INSERT INTO public.delivery_orders (
    order_id, order_timestamp, festival_period, distance_km,
    weather, traffic_level, prep_time_min, rider_rating,
    active_orders, vehicle_type, city_zone, restaurant_id,
    rider_id, actual_delivery_time_min,
    delivery_completed_at, prep_completed_at
)
VALUES
(900001, '2026-12-15 10:00:00', 1, 5.2, 'Clear', 'Low', 15, 4.5, 2, 'bike', 'central', 205, 105, 25, '2026-12-15 10:25:00', '2026-12-15 10:15:00'),
(900002, '2026-12-15 11:00:00', 1, 6.1, 'Clear', 'Medium', 18, 4.3, 3, 'bike', 'central', 205, 105, 30, '2026-12-15 11:30:00', '2026-12-15 11:18:00'),
(900003, '2026-12-15 12:00:00', 1, 4.8, 'Rainy', 'High', 20, 4.6, 4, 'bike', 'central', 205, 105, 20, '2026-12-15 12:20:00', '2026-12-15 12:08:00');
