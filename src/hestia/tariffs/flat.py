import numpy as np
from hestia.tariffs.base import BaseTariff


class FlatTariff(BaseTariff):
    """Single unit-rate tariff — import and export rates are constant across all periods."""

    def __init__(
        self,
        import_rate_p_kwh: float,
        export_rate_p_kwh: float,
        standing_charge_p_day: float,
    ) -> None:
        super().__init__(
            np.full(48, import_rate_p_kwh),
            np.full(48, export_rate_p_kwh),
            standing_charge_p_day,
        )
