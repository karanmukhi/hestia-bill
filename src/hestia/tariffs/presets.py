import numpy as np
from hestia.tariffs.base import BaseTariff
from hestia.tariffs.flat import FlatTariff


def octopus_12m_fixed(
    import_rate: float = 24.5,
    export_rate: float = 15.0,
    standing_charge: float = 61.0,
) -> FlatTariff:
    """Octopus 12-month fixed tariff. Rates in p/kWh, standing charge in p/day."""
    return FlatTariff(import_rate, export_rate, standing_charge)


def flexible_octopus(
    import_rate: float = 24.5,
    export_rate: float = 15.0,
    standing_charge: float = 61.0,
) -> FlatTariff:
    """Flexible Octopus standard variable tariff."""
    return FlatTariff(import_rate, export_rate, standing_charge)


def eon_next_flex(
    import_rate: float = 24.5,
    export_rate: float = 15.0,
    standing_charge: float = 61.0,
) -> FlatTariff:
    """E.ON Next Flex standard variable tariff."""
    return FlatTariff(import_rate, export_rate, standing_charge)


def intelligent_octopus_go(
    cheap_rate: float = 7.0,
    standard_rate: float = 24.5,
    export_rate: float = 15.0,
    standing_charge: float = 61.0,
) -> BaseTariff:
    """Intelligent Octopus Go: cheap rate 23:30-05:30 (periods 47, 0-10), standard otherwise."""
    import_rates = np.full(48, standard_rate)
    cheap_periods = list(range(0, 11)) + [47]
    import_rates[cheap_periods] = cheap_rate
    return BaseTariff(import_rates, np.full(48, export_rate), standing_charge)


def agile_octopus(
    import_rates: np.ndarray,
    export_rate: float = 15.0,
    standing_charge: float = 61.0,
) -> BaseTariff:
    """Agile Octopus: half-hourly import prices (e.g. from the Octopus API), flat SEG export."""
    return BaseTariff(import_rates, np.full(48, export_rate), standing_charge)


def octopus_flux(
    import_rates: np.ndarray,
    export_rates: np.ndarray,
    standing_charge: float = 61.0,
) -> BaseTariff:
    """Octopus Flux: half-hourly import and export rates."""
    return BaseTariff(import_rates, export_rates, standing_charge)
