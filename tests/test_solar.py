import pandas as pd
import pytest
from hestia.solar import SolarGenerator

ONE_WINTER_DAY = pd.date_range("2025-01-15", periods=48, freq="30min")
ONE_SUMMER_DAY = pd.date_range("2025-06-21", periods=48, freq="30min")
ONE_YEAR = pd.date_range("2025-01-01", periods=365 * 48, freq="30min")


def test_get_generation_returns_series_with_correct_length():
    s = SolarGenerator(scenario="medium")
    result = s.get_generation(ONE_WINTER_DAY)
    assert isinstance(result, pd.Series)
    assert len(result) == 48


def test_get_generation_index_matches_time_range():
    s = SolarGenerator(scenario="medium")
    result = s.get_generation(ONE_WINTER_DAY)
    assert result.index.equals(ONE_WINTER_DAY)


def test_get_generation_non_negative():
    s = SolarGenerator(scenario="medium")
    assert (s.get_generation(ONE_YEAR) >= 0).all()


def test_none_less_than_small_less_than_medium_less_than_large():
    none = SolarGenerator(scenario="none").get_generation(ONE_YEAR).sum()
    small = SolarGenerator(scenario="small").get_generation(ONE_YEAR).sum()
    medium = SolarGenerator(scenario="medium").get_generation(ONE_YEAR).sum()
    large = SolarGenerator(scenario="large").get_generation(ONE_YEAR).sum()
    assert none < small < medium < large


def test_get_generation_works_for_all_scenarios():
    for scenario in ("none", "small", "medium", "large"):
        result = SolarGenerator(scenario=scenario).get_generation(ONE_WINTER_DAY)
        assert len(result) == 48
        assert (result >= 0).all()


def test_no_forecast_method():
    s = SolarGenerator(scenario="medium")
    assert not hasattr(s, "get_forecast_generation")


def test_solar_rejects_invalid_scenario():
    with pytest.raises(ValueError):
        SolarGenerator(scenario="huge")
    with pytest.raises(ValueError):
        SolarGenerator(scenario="")
