-- PostgreSQL schema for Food Delivery Time Prediction.
-- The benchmark table is deliberately separate from model feature sources.

CREATE TABLE IF NOT EXISTS public.delivery_orders (
    order_id BIGINT PRIMARY KEY,
    order_timestamp TIMESTAMP NOT NULL,
    festival_period SMALLINT CHECK (festival_period IN (0, 1)),
    distance_km NUMERIC(6, 2) CHECK (distance_km >= 0),
    weather VARCHAR(20),
    traffic_level VARCHAR(20),
    prep_time_min NUMERIC(6, 2) CHECK (prep_time_min >= 0),
    rider_rating NUMERIC(3, 2) CHECK (rider_rating BETWEEN 0 AND 5),
    active_orders SMALLINT CHECK (active_orders >= 0),
    vehicle_type VARCHAR(20),
    city_zone VARCHAR(20),
    restaurant_id BIGINT,
    rider_id BIGINT,
    actual_delivery_time_min NUMERIC(7, 2)
        CHECK (actual_delivery_time_min > 0),
    delivery_completed_at TIMESTAMP,
    prep_completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.validation_orders (
    LIKE public.delivery_orders INCLUDING ALL
);

CREATE TABLE IF NOT EXISTS public.order_history_all (
    order_id BIGINT PRIMARY KEY,
    order_timestamp TIMESTAMP NOT NULL,
    rider_id BIGINT NOT NULL,
    restaurant_id BIGINT NOT NULL,
    actual_delivery_time_min NUMERIC(7, 2),
    prep_time_min NUMERIC(6, 2),
    delivery_completed_at TIMESTAMP,
    prep_completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.delivery_benchmark (
    order_id BIGINT PRIMARY KEY,
    order_timestamp TIMESTAMP NOT NULL,
    festival_period SMALLINT,
    distance_km NUMERIC(6, 2),
    weather VARCHAR(20),
    traffic_level VARCHAR(20),
    prep_time_min NUMERIC(6, 2),
    rider_rating NUMERIC(3, 2),
    active_orders SMALLINT,
    vehicle_type VARCHAR(20),
    city_zone VARCHAR(20),
    restaurant_id BIGINT,
    rider_id BIGINT,
    actual_delivery_time_min NUMERIC(7, 2),
    delivery_completed_at TIMESTAMP,
    prep_completed_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_delivery_order_timestamp
    ON public.delivery_orders (order_timestamp);

CREATE INDEX IF NOT EXISTS idx_delivery_rider_completed
    ON public.delivery_orders (rider_id, delivery_completed_at DESC);

CREATE INDEX IF NOT EXISTS idx_delivery_restaurant_prep_completed
    ON public.delivery_orders (restaurant_id, prep_completed_at DESC);

CREATE INDEX IF NOT EXISTS idx_history_restaurant_prep
    ON public.order_history_all (restaurant_id, prep_completed_at DESC);

CREATE INDEX IF NOT EXISTS idx_history_rider_completed
    ON public.order_history_all (rider_id, delivery_completed_at DESC);

-- API prediction log. Kept in the base schema so a fresh environment
-- can run prediction and history endpoints before the API startup hook runs.
CREATE TABLE IF NOT EXISTS public.prediction_history (
    id BIGSERIAL PRIMARY KEY,
    rider_id BIGINT NOT NULL,
    restaurant_id BIGINT NOT NULL,
    order_timestamp TIMESTAMP NOT NULL,
    distance_km DOUBLE PRECISION,
    rider_rating DOUBLE PRECISION,
    active_orders INTEGER,
    weather VARCHAR(50),
    traffic_level VARCHAR(50),
    vehicle_type VARCHAR(50),
    city_zone VARCHAR(50),
    festival_period SMALLINT,
    predicted_delivery_time_min DOUBLE PRECISION NOT NULL,
    model_name VARCHAR(100),
    model_version VARCHAR(50),
    request_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
