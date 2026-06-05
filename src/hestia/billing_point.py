from dataclasses import dataclass
from typing import Optional
import numpy as np

from hestia.consumption import Consumption
from hestia.solar import SolarGenerator
from hestia.storage import Storage
from hestia.tariffs.base import BaseTariff


@dataclass
class BillingPoint:
    consumption: Consumption
    solar: Optional[SolarGenerator] = None
    storage: Optional[Storage] = None

    def get_daily_cost(self, tariff: BaseTariff) -> float:
        """Estimated daily cost in pounds using forecast profiles and optimal scheduling.

        Note: If storage is provided with a non-zero initial_soc_kwh, the LP will treat
        that pre-stored energy as a free resource. For fair tariff comparisons, construct
        Storage with initial_soc_kwh=0.0. A negative return value indicates the household
        earns export revenue exceeding all import and standing charges for the day.
        """
        demand = self.consumption.get_forecast_consumption()
        generation = (
            self.solar.get_forecast_generation() if self.solar is not None else np.zeros(48)
        )
        if self.storage is not None:
            schedule = self.storage.get_optimal_schedule(
                demand, generation, tariff.import_rates, tariff.export_rates
            )
        else:
            schedule = np.zeros(48)
        return tariff.calculate_cost(demand, generation, schedule)


def compare_tariffs(
    billing_point: BillingPoint,
    tariffs: dict[str, BaseTariff],
) -> dict[str, float]:
    """Returns daily cost in pounds for each named tariff."""
    return {name: billing_point.get_daily_cost(tariff) for name, tariff in tariffs.items()}
