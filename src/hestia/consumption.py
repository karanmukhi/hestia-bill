from dataclasses import dataclass
import numpy as np


def _consumption_shape() -> np.ndarray:
    periods = np.arange(48)
    morning = np.exp(-0.5 * ((periods - 14) / 3) ** 2)   # peak ~07:00
    evening = np.exp(-0.5 * ((periods - 38) / 4) ** 2)   # peak ~19:00
    shape = 0.3 * morning + 0.5 * evening + 0.05 * np.ones(48)
    return shape / shape.sum()


@dataclass
class Consumption:
    annual_kwh: float = 3500.0

    def get_forecast_consumption(self) -> np.ndarray:
        """Returns 48 half-hourly consumption values in kWh."""
        return (self.annual_kwh / 365) * _consumption_shape()

    def get_actual_consumption(self, rng: np.random.Generator | None = None) -> np.ndarray:
        """Returns forecast plus Gaussian noise (std = 10% per period, clipped to zero)."""
        if rng is None:
            rng = np.random.default_rng()
        forecast = self.get_forecast_consumption()
        noise = rng.normal(0.0, 0.1 * forecast)
        return np.maximum(0.0, forecast + noise)
