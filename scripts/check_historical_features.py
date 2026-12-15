
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from api.database import get_historical_features


features = get_historical_features(
    rider_id=105,
    restaurant_id=205,
    order_timestamp="2026-12-15 13:30:00"
)

print("Historical features retrieved:")
print(features)
