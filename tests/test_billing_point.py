import numpy as np
import pytest
from hestia.billing_point import BillingPoint, compare_tariffs
from hestia.consumption import Consumption
from hestia.solar import SolarGenerator
from hestia.storage import Storage
from hestia.tariffs.flat import FlatTariff
from hestia.tariffs.base import BaseTariff


FLAT = FlatTariff(import_rate_p_kwh=24.5, export_rate_p_kwh=15.0, standing_charge_p_day=61.0)


def test_billing_point_cost_is_positive():
    bp = BillingPoint(consumption=Consumption(3500.0))
    assert bp.get_daily_cost(FLAT) > 0


def test_billing_point_solar_reduces_cost():
    bp_no_solar = BillingPoint(consumption=Consumption(3500.0))
    bp_solar = BillingPoint(consumption=Consumption(3500.0), solar=SolarGenerator(4.0))
    assert bp_solar.get_daily_cost(FLAT) < bp_no_solar.get_daily_cost(FLAT)


def test_billing_point_storage_reduces_tou_cost():
    import_rates = np.full(48, 24.5)
    import_rates[:12] = 7.0
    tou = BaseTariff(import_rates, np.full(48, 15.0), 61.0)

    bp_no_storage = BillingPoint(consumption=Consumption(3500.0), solar=SolarGenerator(4.0))
    bp_storage = BillingPoint(
        consumption=Consumption(3500.0),
        solar=SolarGenerator(4.0),
        storage=Storage(10.0, 5.0, initial_soc_kwh=0.0),
    )
    assert bp_storage.get_daily_cost(tou) <= bp_no_storage.get_daily_cost(tou) + 1e-6


def test_billing_point_no_solar_no_storage_pure_import_cost():
    bp = BillingPoint(consumption=Consumption(3500.0))
    daily_kwh = 3500.0 / 365
    expected = (daily_kwh * 24.5 + 61.0) / 100
    assert abs(bp.get_daily_cost(FLAT) - expected) < 1e-4


def test_compare_tariffs_returns_all_names():
    bp = BillingPoint(consumption=Consumption(3500.0))
    tariffs = {"fixed": FLAT, "cheaper": FlatTariff(20.0, 15.0, 61.0)}
    results = compare_tariffs(bp, tariffs)
    assert set(results.keys()) == {"fixed", "cheaper"}


def test_compare_tariffs_cheaper_tariff_has_lower_cost():
    bp = BillingPoint(consumption=Consumption(3500.0))
    tariffs = {
        "expensive": FlatTariff(30.0, 15.0, 61.0),
        "cheap": FlatTariff(20.0, 15.0, 61.0),
    }
    results = compare_tariffs(bp, tariffs)
    assert results["cheap"] < results["expensive"]


def test_full_comparison_intelligent_octopus_vs_fixed():
    """Integration: high-consumption household with storage — IOG beats fixed via overnight arbitrage."""
    from hestia.tariffs.presets import octopus_12m_fixed, intelligent_octopus_go

    # No solar: pure overnight-charging arbitrage scenario
    bp = BillingPoint(
        consumption=Consumption(annual_kwh=5000.0),
        storage=Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=0.0),
    )
    tariffs = {
        "Octopus 12M Fixed": octopus_12m_fixed(),
        "Intelligent Octopus Go": intelligent_octopus_go(),
    }
    results = compare_tariffs(bp, tariffs)

    assert set(results.keys()) == {"Octopus 12M Fixed", "Intelligent Octopus Go"}
    assert all(v > 0 for v in results.values()), "All daily costs should be positive"
    # Overnight cheap charging (7p) then daytime discharge beats flat 24.5p all day
    assert results["Intelligent Octopus Go"] < results["Octopus 12M Fixed"]
