import numpy as np
import pytest
from hestia.tariffs.base import BaseTariff


def test_import_rates_shape():
    t = BaseTariff(np.full(48, 24.5), np.full(48, 15.0), 61.0)
    assert t.import_rates.shape == (48,)


def test_export_rates_shape():
    t = BaseTariff(np.full(48, 24.5), np.full(48, 15.0), 61.0)
    assert t.export_rates.shape == (48,)


def test_calculate_cost_pure_import():
    # 48 periods × 0.2 kWh = 9.6 kWh/day at 24.5p + 61p standing charge
    t = BaseTariff(np.full(48, 24.5), np.full(48, 15.0), 61.0)
    consumption = np.full(48, 0.2)
    generation = np.zeros(48)
    schedule = np.zeros(48)
    cost = t.calculate_cost(consumption, generation, schedule)
    expected = (9.6 * 24.5 + 61.0) / 100
    assert abs(cost - expected) < 1e-4


def test_calculate_cost_export_reduces_bill():
    t = BaseTariff(np.full(48, 24.5), np.full(48, 15.0), 61.0)
    consumption = np.zeros(48)
    generation = np.full(48, 0.1)
    schedule = np.zeros(48)
    cost_with_export = t.calculate_cost(consumption, generation, schedule)
    cost_no_export = t.calculate_cost(consumption, np.zeros(48), schedule)
    assert cost_with_export < cost_no_export


def test_calculate_cost_requires_48_period_rates():
    with pytest.raises(ValueError):
        BaseTariff(np.full(47, 24.5), np.full(48, 15.0), 61.0)
    with pytest.raises(ValueError):
        BaseTariff(np.full(48, 24.5), np.full(47, 15.0), 61.0)
