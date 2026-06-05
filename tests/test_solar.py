import numpy as np
import pytest
from hestia.solar import SolarGenerator


def test_forecast_generation_shape():
    s = SolarGenerator(capacity_kwp=4.0)
    assert s.get_forecast_generation().shape == (48,)


def test_forecast_generation_non_negative():
    s = SolarGenerator(capacity_kwp=4.0)
    assert np.all(s.get_forecast_generation() >= 0)


def test_forecast_generation_sums_to_daily_kwh():
    daily = 9.3
    s = SolarGenerator(capacity_kwp=4.0, daily_generation_kwh=daily)
    assert abs(s.get_forecast_generation().sum() - daily) < 1e-6


def test_forecast_generation_scales_with_capacity():
    s1 = SolarGenerator(capacity_kwp=2.0)
    s2 = SolarGenerator(capacity_kwp=4.0)
    assert np.allclose(s2.get_forecast_generation(), 2.0 * s1.get_forecast_generation())


def test_forecast_generation_zero_at_night():
    # Periods 0-11 (00:00-06:00) should produce no generation
    s = SolarGenerator(capacity_kwp=4.0)
    assert np.all(s.get_forecast_generation()[:12] == 0.0)


def test_actual_generation_non_negative():
    s = SolarGenerator(capacity_kwp=4.0)
    actual = s.get_actual_generation(np.random.default_rng(42))
    assert np.all(actual >= 0)


def test_actual_generation_works_with_default_rng():
    s = SolarGenerator(capacity_kwp=4.0)
    actual = s.get_actual_generation()
    assert actual.shape == (48,)
    assert np.all(actual >= 0)


def test_solar_rejects_non_positive_capacity():
    with pytest.raises(ValueError):
        SolarGenerator(capacity_kwp=0.0)
    with pytest.raises(ValueError):
        SolarGenerator(capacity_kwp=-1.0)
