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
        if not (0.0 <= self.initial_soc_kwh <= self.energy_capacity_kwh):
            raise ValueError(
                f"initial_soc_kwh must be in [0, {self.energy_capacity_kwh}], got {self.initial_soc_kwh}"
            )

    def get_self_consumption_schedule(
        self,
        consumption: np.ndarray,
        generation: np.ndarray,
    ) -> np.ndarray:
        """Greedy schedule: charge on surplus, discharge on deficit. Returns kWh per period.

        Positive = charging (drawing extra from grid/generation).
        Negative = discharging (reducing grid import).
        """
        if len(consumption) != 48 or len(generation) != 48:
            raise ValueError("consumption and generation must each have 48 elements")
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

    def get_optimal_schedule(
        self,
        consumption: np.ndarray,
        generation: np.ndarray,
        import_rates: np.ndarray,
        export_rates: np.ndarray,
    ) -> np.ndarray:
        """LP-optimal charge/discharge schedule minimising tariff cost. Returns kWh per period.

        Falls back to self-consumption schedule if the LP solver fails.
        """
        from scipy.optimize import linprog

        if len(consumption) != 48 or len(generation) != 48:
            raise ValueError("consumption and generation must each have 48 elements")
        if len(import_rates) != 48 or len(export_rates) != 48:
            raise ValueError("import_rates and export_rates must each have 48 elements")

        n = 48
        max_e = self.power_capacity_kw * 0.5  # max kWh per period
        net = consumption - generation

        # x = [charge_0..47, import_0..47, export_0..47]
        c_obj = np.concatenate([np.zeros(n), import_rates, -export_rates])

        # Equality: -charge[t] + import[t] - export[t] = net[t]
        A_eq = np.zeros((n, 3 * n))
        for t in range(n):
            A_eq[t, t] = -1.0
            A_eq[t, n + t] = 1.0
            A_eq[t, 2 * n + t] = -1.0
        b_eq = net

        # SOC constraints via cumulative sum of charge
        cumsum = np.tril(np.ones((n, n)))
        A_upper = np.zeros((n, 3 * n))
        A_upper[:, :n] = cumsum
        b_upper = np.full(n, self.energy_capacity_kwh - self.initial_soc_kwh)

        A_lower = np.zeros((n, 3 * n))
        A_lower[:, :n] = -cumsum
        b_lower = np.full(n, self.initial_soc_kwh)

        A_ub = np.vstack([A_upper, A_lower])
        b_ub = np.concatenate([b_upper, b_lower])

        bounds = [(-max_e, max_e)] * n + [(0, None)] * n + [(0, None)] * n

        result = linprog(
            c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
            bounds=bounds, method="highs",
        )

        if not result.success:
            return self.get_self_consumption_schedule(consumption, generation)
        return result.x[:n]
