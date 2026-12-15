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

-- The API prediction test needs prior completed events in the production history source.
INSERT INTO public.order_history_all (
    order_id, order_timestamp, rider_id, restaurant_id,
    actual_delivery_time_min, prep_time_min,
    delivery_completed_at, prep_completed_at
)
SELECT
    order_id, order_timestamp, rider_id, restaurant_id,
    actual_delivery_time_min, prep_time_min,
    delivery_completed_at, prep_completed_at
FROM public.delivery_orders
WHERE order_id BETWEEN 900001 AND 900003;
