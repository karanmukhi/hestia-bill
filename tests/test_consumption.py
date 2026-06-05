import numpy as np
import pytest
from hestia.consumption import Consumption


def test_forecast_consumption_shape():
    c = Consumption(annual_kwh=3500.0)
    assert c.get_forecast_consumption().shape == (48,)


def test_forecast_consumption_sums_to_daily_total():
    c = Consumption(annual_kwh=3500.0)
    expected_daily = 3500.0 / 365
    assert abs(c.get_forecast_consumption().sum() - expected_daily) < 1e-6


def test_forecast_consumption_non_negative():
    c = Consumption(annual_kwh=3500.0)
    assert np.all(c.get_forecast_consumption() >= 0)


def test_actual_consumption_shape():
    c = Consumption(annual_kwh=3500.0)
    assert c.get_actual_consumption(np.random.default_rng(42)).shape == (48,)


def test_actual_consumption_non_negative():
    c = Consumption(annual_kwh=3500.0)
    actual = c.get_actual_consumption(np.random.default_rng(42))
    assert np.all(actual >= 0)


def test_forecast_consumption_scales_with_annual_kwh():
    c1 = Consumption(annual_kwh=3500.0)
    c2 = Consumption(annual_kwh=7000.0)
    ratio = c2.get_forecast_consumption() / c1.get_forecast_consumption()
    assert np.allclose(ratio, 2.0)


def test_actual_consumption_works_with_default_rng():
    c = Consumption(annual_kwh=3500.0)
    actual = c.get_actual_consumption()  # no rng argument
    assert actual.shape == (48,)
    assert np.all(actual >= 0)


def test_consumption_rejects_non_positive_annual_kwh():
    with pytest.raises(ValueError):
        Consumption(annual_kwh=0.0)
    with pytest.raises(ValueError):
        Consumption(annual_kwh=-100.0)
