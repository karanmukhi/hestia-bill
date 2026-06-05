from dataclasses import dataclass
from typing import Optional
import numpy as np


@dataclass
class Storage:
    energy_capacity_kwh: float
    power_capacity_kw: float
    initial_soc_kwh: Optional[float] = None

    def __post_init__(self) -> None:
        if self.energy_capacity_kwh <= 0:
            raise ValueError(f"energy_capacity_kwh must be positive, got {self.energy_capacity_kwh}")
        if self.power_capacity_kw <= 0:
            raise ValueError(f"power_capacity_kw must be positive, got {self.power_capacity_kw}")
        if self.initial_soc_kwh is None:
            self.initial_soc_kwh = 0.5 * self.energy_capacity_kwh

    def get_self_consumption_schedule(
        self,
        consumption: np.ndarray,
        generation: np.ndarray,
    ) -> np.ndarray:
        """Greedy schedule: charge on surplus, discharge on deficit. Returns kWh per period.

        Positive = charging (drawing extra from grid/generation).
        Negative = discharging (reducing grid import).
        """
        max_per_period = self.power_capacity_kw * 0.5  # kW × 0.5 h
        schedule = np.zeros(48)
        soc = self.initial_soc_kwh

        for t in range(48):
            surplus = generation[t] - consumption[t]
            if surplus > 0:
                charge = min(surplus, max_per_period, self.energy_capacity_kwh - soc)
                schedule[t] = charge
                soc += charge
            else:
                deficit = -surplus
                discharge = min(deficit, max_per_period, soc)
                schedule[t] = -discharge
                soc -= discharge

        return schedule
