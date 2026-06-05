"""
Generate year-long consumption and generation CSV benchmark scenarios.

Each scenario produces two CSVs:
  <name>_consumption.csv  — columns: timestamp, consumption_kwh
  <name>_solar.csv        — columns: timestamp, solar_kwh
17,520 rows per file (365 days × 48 half-hour periods).
"""

import numpy as np
import pandas as pd
from pathlib import Path

RNG_SEED = 42
YEAR = 2025
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "scenarios"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def seasonal_consumption_factor(day_of_year: np.ndarray) -> np.ndarray:
    """Higher in winter, lower in summer (UK heating pattern)."""
    return 1.0 + 0.3 * np.cos(2 * np.pi * (day_of_year - 15) / 365)


def weekend_consumption_factor(weekday: np.ndarray) -> np.ndarray:
    """Weekends shift consumption later and slightly higher overall."""
    return np.where(weekday >= 5, 1.05, 1.0)


def daily_consumption_shape(is_weekend: bool) -> np.ndarray:
    """48 half-hourly normalised shape. Weekends have a later morning peak."""
    periods = np.arange(48)
    morning_peak = 16 if is_weekend else 14   # ~08:00 weekend, ~07:00 weekday
    morning = np.exp(-0.5 * ((periods - morning_peak) / 3) ** 2)
    evening = np.exp(-0.5 * ((periods - 38) / 4) ** 2)
    shape = 0.3 * morning + 0.5 * evening + 0.05 * np.ones(48)
    return shape / shape.sum()


def seasonal_solar_factor(day_of_year: np.ndarray) -> np.ndarray:
    """Daily kWh per kWp: ~0.5 in Dec, ~4.5 in Jun (UK average)."""
    return 2.5 + 2.0 * np.sin(2 * np.pi * (day_of_year - 80) / 365)


def daily_solar_shape(day_of_year: int) -> np.ndarray:
    """Bell curve whose width varies with season (longer days in summer)."""
    periods = np.arange(48)
    # Sunrise/sunset half-hour periods vary between ~8 (Dec) and ~40 (Jun)
    half_window = 10 + 4 * np.sin(2 * np.pi * (day_of_year - 172) / 365)
    shape = np.maximum(0.0, np.sin(np.pi * (periods - (24 - half_window)) / (2 * half_window)))
    total = shape.sum()
    return shape / total if total > 0 else shape


def generate_consumption_scenario(
    annual_kwh: float,
    rng: np.random.Generator,
) -> pd.DataFrame:
    timestamps = pd.date_range(f"{YEAR}-01-01", periods=365 * 48, freq="30min")
    dates = timestamps.normalize().unique()
    assert len(dates) == 365

    rows_cons = []
    rows_solar = []

    for date in dates:
        doy = date.day_of_year
        weekday = date.weekday()
        is_weekend = weekday >= 5

        # --- consumption ---
        shape = daily_consumption_shape(is_weekend)
        daily_kwh = (annual_kwh / 365) * seasonal_consumption_factor(doy) * weekend_consumption_factor(weekday)
        forecast = daily_kwh * shape
        noise = rng.normal(0.0, 0.1 * forecast)
        actual = np.maximum(0.0, forecast + noise)
        rows_cons.append(actual)


    consumption = np.concatenate(rows_cons)


    consumption_df = pd.DataFrame({"timestamp": timestamps, "consumption_kwh": consumption})
    return consumption_df


def generate_solar_scenario(
    capacity_kwp: float,
    rng: np.random.Generator,
) -> pd.DataFrame:
    timestamps = pd.date_range(f"{YEAR}-01-01", periods=365 * 48, freq="30min")
    dates = timestamps.normalize().unique()
    assert len(dates) == 365

    rows_solar = []
    for date in dates:
        doy = date.day_of_year
        shape = daily_solar_shape(doy)
        daily_kwh_per_kwp = seasonal_solar_factor(doy)
        base = daily_kwh_per_kwp * capacity_kwp * shape
        weather_factor = np.clip(rng.normal(1.0, 0.3), 0.0, None)
        actual = base * weather_factor
        rows_solar.append(actual)

    solar = np.concatenate(rows_solar)
    solar_df = pd.DataFrame({"timestamp": timestamps, "solar_kwh": solar})
    return solar_df

CONSUMPTION_SCENARIOS = [
    ("low_consumption",         2000.0),
    ("medium_consumption",      3500.0),
    ("high_consumption",        6000.0)
]

SOLAR_SCENARIOS = [
    ("no_solar",                0.0),
    ("small_solar",             3.0),
    ("medium_solar",            6.0),
    ("large_solar",             10.0)]

if __name__ == "__main__":
    rng = np.random.default_rng(RNG_SEED)

    for name, annual_kwh in CONSUMPTION_SCENARIOS:
        consumption_df = generate_consumption_scenario(annual_kwh, rng)
        consumption_df.to_csv(OUTPUT_DIR / f"consumption/{name}.csv", index=False)

    for name, capacity_kwp in SOLAR_SCENARIOS:
        solar_df = generate_solar_scenario(capacity_kwp, rng)
        solar_df.to_csv(OUTPUT_DIR / f"solar/{name}.csv", index=False)

    print(f"\nCSVs written to {OUTPUT_DIR}")
