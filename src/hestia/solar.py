from dataclasses import dataclass
from typing import Optional
import numpy as np


def _build_solar_shape() -> np.ndarray:
    """Bell curve active from period 12 (06:00) to period 40 (20:00), peaking at period 26 (13:00)."""
    periods = np.arange(48)
    shape = np.maximum(0.0, np.sin(np.pi * (periods - 12) / 28))
    total = shape.sum()
    return shape / total if total > 0 else shape


_SOLAR_SHAPE: np.ndarray = _build_solar_shape()


@dataclass
class SolarGenerator:
    capacity_kwp: float
    daily_generation_kwh: Optional[float] = None

    def __post_init__(self) -> None:
        if self.capacity_kwp <= 0:
            raise ValueError(f"capacity_kwp must be positive, got {self.capacity_kwp}")
        if self.daily_generation_kwh is None:
            self.daily_generation_kwh = (3400.0 / 365) * (self.capacity_kwp / 4.0)

    def get_forecast_generation(self) -> np.ndarray:
        """Returns 48 half-hourly generation values in kWh."""
        return self.daily_generation_kwh * _SOLAR_SHAPE

    def get_actual_generation(self, rng: Optional[np.random.Generator] = None) -> np.ndarray:
        """Returns forecast scaled by a single weather factor (models day-level cloud cover)."""
        if rng is None:
            rng = np.random.default_rng()
        weather_factor = float(np.clip(rng.normal(1.0, 0.3), 0.0, None))
        return self.get_forecast_generation() * weather_factor
