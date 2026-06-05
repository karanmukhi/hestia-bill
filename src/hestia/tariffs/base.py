import numpy as np


class BaseTariff:
    """Stores 48-period half-hourly import/export rates and computes daily cost."""

    def __init__(
        self,
        import_rates: np.ndarray,
        export_rates: np.ndarray,
        standing_charge_p_day: float,
    ) -> None:
        if len(import_rates) != 48 or len(export_rates) != 48:
            raise ValueError("import_rates and export_rates must each have 48 elements")
        self.import_rates = np.asarray(import_rates, dtype=float)
        self.export_rates = np.asarray(export_rates, dtype=float)
        self.standing_charge_p_day = float(standing_charge_p_day)

    def calculate_cost(
        self,
        consumption: np.ndarray,
        generation: np.ndarray,
        storage_schedule: np.ndarray,
    ) -> float:
        """Returns total daily cost in pounds.

        Args:
            consumption: 48-element array of household demand in kWh per period.
            generation: 48-element array of solar generation in kWh per period.
            storage_schedule: 48-element array; positive = charging, negative = discharging (kWh).

        Returns:
            Daily cost in pounds (positive = net payment to supplier).
        """
        net = consumption - generation + storage_schedule
        import_kwh = np.maximum(0.0, net)
        export_kwh = np.maximum(0.0, -net)
        cost_pence = (
            np.dot(self.import_rates, import_kwh)
            - np.dot(self.export_rates, export_kwh)
            + self.standing_charge_p_day
        )
        return cost_pence / 100.0
