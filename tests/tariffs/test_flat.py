import numpy as np
from hestia.tariffs.flat import FlatTariff


def test_flat_tariff_import_rates_are_uniform():
    t = FlatTariff(import_rate_p_kwh=24.5, export_rate_p_kwh=15.0, standing_charge_p_day=61.0)
    assert np.all(t.import_rates == 24.5)
    assert t.import_rates.shape == (48,)


def test_flat_tariff_export_rates_are_uniform():
    t = FlatTariff(import_rate_p_kwh=24.5, export_rate_p_kwh=15.0, standing_charge_p_day=61.0)
    assert np.all(t.export_rates == 15.0)


def test_flat_tariff_standing_charge():
    t = FlatTariff(import_rate_p_kwh=24.5, export_rate_p_kwh=15.0, standing_charge_p_day=61.0)
    assert t.standing_charge_p_day == 61.0


def test_flat_tariff_calculate_cost():
    t = FlatTariff(24.5, 15.0, 61.0)
    consumption = np.full(48, 0.2)   # 9.6 kWh
    generation = np.zeros(48)
    schedule = np.zeros(48)
    expected = (9.6 * 24.5 + 61.0) / 100
    assert abs(t.calculate_cost(consumption, generation, schedule) - expected) < 1e-4
