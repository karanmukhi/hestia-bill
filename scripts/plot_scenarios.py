"""Plot consumption and solar generation profiles from scenario CSVs."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "scenarios"
OUT = Path(__file__).parent.parent / "data" / "scenario_profiles.png"

# Use scenario_05 (medium consumption + 4 kWp solar) — both profiles are meaningful
df = pd.read_csv(DATA_DIR / "scenario_05_medium_consumption_medium_solar.csv", parse_dates=["timestamp"])
df = df.set_index("timestamp")

# Daily totals
daily = df.resample("D").sum()

# Sample days: mid-winter (Jan 15) and mid-summer (Jun 21)
winter_day = df.loc["2025-01-15"]
summer_day = df.loc["2025-06-21"]
times = np.arange(48) * 0.5  # hours 0–23.5

fig, axes = plt.subplots(3, 1, figsize=(12, 11))
fig.suptitle("Scenario 05 — Medium Consumption (3,500 kWh/yr) + 4 kWp Solar", fontsize=13, y=0.98)

# ── Panel 1: full-year daily totals ────────────────────────────────────────
ax = axes[0]
ax.fill_between(daily.index, daily["consumption_kwh"], alpha=0.5, color="#d94f3d", label="Consumption")
ax.fill_between(daily.index, daily["solar_kwh"],       alpha=0.5, color="#f5a623", label="Solar generation")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.set_ylabel("Daily energy (kWh)")
ax.set_title("Full year — daily totals")
ax.legend(loc="upper right")
ax.set_xlim(daily.index[0], daily.index[-1])

# ── Panel 2: winter day half-hourly ────────────────────────────────────────
ax = axes[1]
ax.step(times, winter_day["consumption_kwh"].values, where="post", color="#d94f3d", label="Consumption")
ax.step(times, winter_day["solar_kwh"].values,       where="post", color="#f5a623", label="Solar generation")
ax.fill_between(times, winter_day["consumption_kwh"].values, alpha=0.15, color="#d94f3d", step="post")
ax.fill_between(times, winter_day["solar_kwh"].values,       alpha=0.15, color="#f5a623", step="post")
ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)])
ax.set_ylabel("kWh per half-hour")
ax.set_title("Winter day (15 Jan)")
ax.legend(loc="upper right")
ax.set_xlim(0, 23.5)

# ── Panel 3: summer day half-hourly ────────────────────────────────────────
ax = axes[2]
ax.step(times, summer_day["consumption_kwh"].values, where="post", color="#d94f3d", label="Consumption")
ax.step(times, summer_day["solar_kwh"].values,       where="post", color="#f5a623", label="Solar generation")
ax.fill_between(times, summer_day["consumption_kwh"].values, alpha=0.15, color="#d94f3d", step="post")
ax.fill_between(times, summer_day["solar_kwh"].values,       alpha=0.15, color="#f5a623", step="post")
ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)])
ax.set_ylabel("kWh per half-hour")
ax.set_title("Summer day (21 Jun)")
ax.legend(loc="upper right")
ax.set_xlim(0, 23.5)

plt.tight_layout()
plt.savefig(OUT, dpi=150, bbox_inches="tight")
print(f"Saved to {OUT}")
