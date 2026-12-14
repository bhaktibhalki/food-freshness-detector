"""Feature engineering shared by training and the live app.
Using the SAME function in both places avoids train/serve mismatch."""
import pandas as pd

WINDOW = 5
FEATURES = [
    "gas", "temperature", "humidity",
    "gas_roll_mean", "gas_roll_std", "gas_delta",
    "temp_roll_mean", "hum_roll_mean",
]


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add rolling averages and short-term change (delta) features.
    Expects columns: gas, temperature, humidity (and optionally 'session')."""
    df = df.copy()
    group = df["session"] if "session" in df.columns else pd.Series(0, index=df.index)
    g = df.groupby(group)

    df["gas_roll_mean"] = g["gas"].transform(lambda s: s.rolling(WINDOW, min_periods=1).mean())
    df["gas_roll_std"] = g["gas"].transform(lambda s: s.rolling(WINDOW, min_periods=1).std()).fillna(0)
    df["gas_delta"] = g["gas"].diff().fillna(0)
    df["temp_roll_mean"] = g["temperature"].transform(lambda s: s.rolling(WINDOW, min_periods=1).mean())
    df["hum_roll_mean"] = g["humidity"].transform(lambda s: s.rolling(WINDOW, min_periods=1).mean())
    return df
