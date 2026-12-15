UPDATE public.validation_orders
SET
    delivery_completed_at =
        order_timestamp
        + actual_delivery_time_min * INTERVAL '1 minute',

    prep_completed_at =
        order_timestamp
        + prep_time_min * INTERVAL '1 minute';