# Operations Recommendations

## Objective

Use the model's observed delay drivers to suggest operational actions for delivery managers. The evidence comes from a synthetic dataset and SHAP analysis, so these recommendations are hypotheses to validate with real operational data—not proof of causality.

## Recommendations

### 1. Prioritize orders with long delivery distances

Distance was the most influential feature in the analyzed SHAP results. Operations teams can use predicted delivery duration to identify long-distance orders early, review delivery-zone coverage, and consider assigning orders to closer eligible riders where routing and capacity permit.

### 2. Monitor high-traffic conditions

Traffic was among the important model features, and the synthetic generator increases traffic during peak and festival periods. Teams should monitor high-traffic zones and avoid relying on a single static ETA for all times of day. Live traffic feeds would be needed to validate this strategy in production.

### 3. Balance rider workload

Active orders were among the influential features. Dispatch systems should monitor rider workload and avoid assigning additional orders when a rider is already near the operational capacity limit. Any workload threshold should be tested against real delivery outcomes and safety constraints.

### 4. Account for vehicle and zone differences

Vehicle type and city zone also influenced model predictions. Delivery policies and ETA calibration can be evaluated separately by vehicle and zone, but changes should be based on measured error by segment rather than assumptions about a particular vehicle or neighborhood.

### 5. Prepare for festival-season shifts

The sealed-test evaluation shows higher MAE for the strong festival-shift group (7.9785 minutes) than for the normal group (6.5806 minutes). During festival periods, operations teams should monitor demand, traffic, workload, and prediction error by time window. If error rises, communicate wider ETA uncertainty and investigate whether the current model needs recalibration or retraining using newly available historical data.

## Monitoring Plan

Track the following indicators over time:

- MAE by normal, ordinary-festival, and strong-shift periods.
- MAE by distance band, traffic level, vehicle type, and city zone.
- Percentage of orders with missing traffic, weather, preparation, or rider-rating values.
- Distribution of active orders and delivery distances compared with the training period.
- Prediction latency and historical-feature query latency.

## Limitations

The dataset is synthetic, and the relationships are manually specified. SHAP describes model behavior rather than causal effects. These recommendations should be treated as operational hypotheses and validated with real delivery logs, controlled pilots, and segment-level error analysis before being adopted.
