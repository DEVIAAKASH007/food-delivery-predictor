# Model Evaluation and Experimental Results

## 1. Evaluation Strategy

The project uses chronological data splitting to simulate real-world prediction scenarios.

| Dataset | Records | Purpose |
|---|---:|---|
| Training | 350,000 | Model training |
| Validation | 75,000 | Model comparison and selection |
| Sealed Test | 75,000 | Final evaluation |

The dataset was sorted by order timestamp before splitting.

The sealed test set was kept separate from model training and hyperparameter tuning.

## 2. Evaluation Metrics

The following regression metrics were used:

- **MAE (Mean Absolute Error):** Average absolute difference between predicted and actual delivery time.
- **RMSE (Root Mean Squared Error):** Penalizes larger prediction errors more heavily.
- **R² Score:** Measures the proportion of target variance explained by the model.

## 3. Model Comparison

The order-time prediction experiment compares a naive baseline, an XGBoost baseline and an XGBoost model enhanced with SQL historical features.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Naive Median | 14.4132 | 19.5288 | -0.0269 |
| XGBoost Baseline | 6.620335 | 8.543643 | 0.803450 |
| XGBoost + SQL History | 6.616862 | 8.539161 | 0.803656 |

### Observations

- XGBoost substantially outperforms the naive median baseline.
- Historical SQL features provide a small improvement over the baseline XGBoost model.
- The enhanced model reduces MAE by approximately 0.0525% compared with the baseline XGBoost model.
- The historical features are useful to evaluate, although their measured contribution in this experiment is limited.

**Important:** These order-time models do not use `prep_time_min` as an input feature because actual preparation duration is not available when the order is placed.

Earlier experiments using preparation time as an input feature are not directly comparable to these order-time results.

## 4. SQL Historical Feature Engineering

Four historical features were added:

1. `previous_20_delivery_avg`
2. `previous_delivery_count`
3. `previous_20_prep_avg`
4. `previous_prep_count`

Historical records are selected using completion timestamps strictly earlier than the current order timestamp.

The implementation uses PostgreSQL LATERAL queries and indexes on rider and restaurant completion timestamps.

This prevents future completed events from contributing to an earlier prediction.

Synthetic preparation completion time assumes preparation starts at order placement. This is a simplifying assumption, not an observed operational timestamp.

## 5. SHAP Explainability

SHAP TreeExplainer was used to interpret the enhanced XGBoost model.

The analysis used a sample of 1,000 validation records.

### Top Features by Mean Absolute SHAP Value

| Feature | Mean Absolute SHAP |
|---|---:|
| distance_km | 11.443319 |
| traffic_level_High | 2.583007 |
| traffic_level_Low | 2.129705 |
| vehicle_type_Bicycle | 2.010174 |
| active_orders | 1.926507 |
| order_hour | 1.163296 |
| festival_period | 1.123224 |
| weather_Rainy | 0.939779 |
| city_zone_Central | 0.910101 |
| weather_Stormy | 0.828744 |

### Key Observations

- Distance is the strongest feature by mean absolute SHAP value.
- Traffic conditions and vehicle type also contribute substantially.
- Rider workload and order timing are relevant prediction factors.
- Historical SQL features have relatively small contributions in this experiment.

SHAP values describe model contributions and should not be interpreted as proof of causal relationships.

## 6. Festival Distribution-Shift Evaluation

The final evaluation was performed on the 75,000-record sealed test set.

The evaluation used chronological replay to ensure historical events became available only after their synthetic completion timestamps.

### Results

| Evaluation Group | Records | MAE | RMSE | R² |
|---|---:|---:|---:|---:|
| Overall | 75,000 | 6.9254 | 9.0797 | 0.8262 |
| Normal Period | 56,504 | 6.5806 | 8.4870 | 0.7876 |
| Strong Festival Shift | 18,496 | 7.9785 | 10.6886 | 0.7854 |

### Observations

- The model performs better during normal periods than during strong festival-shift periods.
- Strong festival-shift MAE is approximately 21.2% higher than normal-period MAE.
- This indicates reduced prediction accuracy under the simulated festival disruption.

No ordinary-festival test group was available because the remaining festival windows in the sealed test period were classified as strong festival shift.

### Important Evaluation Notes

- The test evaluation is a retrospective chronological replay.
- Completed outcomes from earlier test orders become available to later predictions only after their synthetic completion times.
- Synthetic preparation completion assumes preparation starts at order placement.
- Festival-shift findings reflect the synthetic data-generation assumptions and should not be treated as real-world performance claims.

## 7. Database Index Performance

An earlier index experiment on the 350,000-row `delivery_orders` table used PostgreSQL `EXPLAIN ANALYZE`. These timings are not evidence for a 500,000-row benchmark.

### Rider Historical Query

| Configuration | Execution Time |
|---|---:|
| With indexes | 5.809 ms |
| Without indexes | 46.915 ms |

Observed reduction: approximately 87.62%.

### Restaurant Historical Query

| Configuration | Execution Time |
|---|---:|
| With indexes | 9.623 ms |
| Without indexes | 33.895 ms |

Observed reduction: approximately 71.61%.

These are observed single-run timings from the 350K training table and can vary with caching, database load and parallel execution. A separate 500K-row benchmark is reproducible through `scripts/benchmark_database_500k.py`; its actual plans and timings remain pending until it is run. See [Database Performance](DATABASE_PERFORMANCE.md).

## 8. Business Recommendations

Based on the model's feature importance and simulated festival evaluation:

1. Use distance-aware delivery time estimates.
2. Consider traffic conditions when assigning delivery routes.
3. Account for vehicle suitability over different distances.
4. Balance active orders across riders.
5. Consider additional operational buffers during festival periods.
6. Monitor prediction errors separately across normal and high-disruption periods.

These are model-informed recommendations, not proven causal interventions.

## 9. Limitations

- The dataset is synthetic rather than collected from a real food delivery platform.
- Feature relationships were manually defined during data generation.
- Historical preparation completion times are based on a simplifying assumption.
- Rider and restaurant identifiers are independently sampled.
- Traffic and weather effects are simplified.
- Festival disruptions are simulated.
- Performance on real-world operational data may differ.

## 10. Conclusion

The experiments demonstrate an end-to-end order-time delivery prediction workflow using synthetic data, XGBoost, PostgreSQL historical features, SHAP explainability and FastAPI deployment.

The enhanced model achieves an MAE of 6.616862 minutes on validation data. Final chronological test evaluation shows an overall MAE of 6.9254 minutes, with higher error during the simulated strong festival-shift period.

The results highlight the importance of temporal validation, leakage-safe feature engineering and monitoring model performance under distribution shifts.