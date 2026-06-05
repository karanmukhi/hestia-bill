from dataclasses import dataclass
from pathlib import Path
import pandas as pd

_DATA_DIR = Path(__file__).parent.parent.parent / "data" / "scenarios" / "consumption"
_SCENARIO_FILES = {
    "low": "low_consumption.csv",
    "medium": "medium_consumption.csv",
    "high": "high_consumption.csv",
}


@dataclass
class Consumption:
    scenario: str

    def __post_init__(self) -> None:
        if self.scenario not in _SCENARIO_FILES:
            raise ValueError(f"scenario must be one of {list(_SCENARIO_FILES)}, got {self.scenario!r}")
        path = _DATA_DIR / _SCENARIO_FILES[self.scenario]
        df = pd.read_csv(path, parse_dates=["timestamp"], index_col="timestamp")
        self._series = df["consumption_kwh"]

    def get_consumption(self, time_range: pd.DatetimeIndex) -> pd.Series:
        """Returns half-hourly consumption in kWh for the given time range."""
        return self._series.reindex(time_range)
