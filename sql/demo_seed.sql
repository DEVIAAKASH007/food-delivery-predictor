-- Small synthetic starter history for a fresh hosted demo database.
-- The full 425K training + validation history remains reproducible locally
-- through scripts/build_order_history.py and is not replaced by this sample.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM public.order_history_all) THEN
        INSERT INTO public.order_history_all (
            order_id,
            order_timestamp,
            rider_id,
            restaurant_id,
            actual_delivery_time_min,
            prep_time_min,
            delivery_completed_at,
            prep_completed_at
        )
        VALUES
            (990001, '2025-12-14 10:00:00', 105, 205, 25, 15,
             '2025-12-14 10:25:00', '2025-12-14 10:15:00'),
            (990002, '2025-12-14 11:00:00', 105, 205, 30, 18,
             '2025-12-14 11:30:00', '2025-12-14 11:18:00'),
            (990003, '2025-12-14 12:00:00', 105, 205, 20, 20,
             '2025-12-14 12:20:00', '2025-12-14 12:08:00')
        ON CONFLICT (order_id) DO NOTHING;
    END IF;
END $$;
