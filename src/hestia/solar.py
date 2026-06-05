from dataclasses import dataclass
from pathlib import Path
import pandas as pd

_DATA_DIR = Path(__file__).parent.parent.parent / "data" / "scenarios" / "solar"
_SCENARIO_FILES = {
    "none": "no_solar.csv",
    "small": "small_solar.csv",
    "medium": "medium_solar.csv",
    "large": "large_solar.csv",
}


@dataclass
class SolarGenerator:
    scenario: str

    def __post_init__(self) -> None:
        if self.scenario not in _SCENARIO_FILES:
            raise ValueError(f"scenario must be one of {list(_SCENARIO_FILES)}, got {self.scenario!r}")
        path = _DATA_DIR / _SCENARIO_FILES[self.scenario]
        df = pd.read_csv(path, parse_dates=["timestamp"], index_col="timestamp")
        self._series = df["solar_kwh"]

    def get_generation(self, time_range: pd.DatetimeIndex) -> pd.Series:
        """Returns half-hourly solar generation in kWh for the given time range."""
        return self._series.reindex(time_range)
