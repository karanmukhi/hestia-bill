import pandas as pd
import pytest
from hestia.consumption import Consumption

ONE_DAY = pd.date_range("2025-01-15", periods=48, freq="30min")
ONE_YEAR = pd.date_range("2025-01-01", periods=365 * 48, freq="30min")


def test_get_consumption_returns_series_with_correct_length():
    c = Consumption(scenario="medium")
    result = c.get_consumption(ONE_DAY)
    assert isinstance(result, pd.Series)
    assert len(result) == 48


def test_get_consumption_index_matches_time_range():
    c = Consumption(scenario="medium")
    result = c.get_consumption(ONE_DAY)
    assert result.index.equals(ONE_DAY)


def test_get_consumption_non_negative():
    c = Consumption(scenario="medium")
    assert (c.get_consumption(ONE_YEAR) >= 0).all()


def test_low_less_than_medium_less_than_high():
    low = Consumption(scenario="low").get_consumption(ONE_YEAR).sum()
    med = Consumption(scenario="medium").get_consumption(ONE_YEAR).sum()
    high = Consumption(scenario="high").get_consumption(ONE_YEAR).sum()
    assert low < med < high


def test_get_consumption_works_for_all_scenarios():
    for scenario in ("low", "medium", "high"):
        result = Consumption(scenario=scenario).get_consumption(ONE_DAY)
        assert len(result) == 48
        assert (result >= 0).all()


def test_no_forecast_method():
    c = Consumption(scenario="medium")
    assert not hasattr(c, "get_forecast_consumption")


def test_consumption_rejects_invalid_scenario():
    with pytest.raises(ValueError):
        Consumption(scenario="extreme")
    with pytest.raises(ValueError):
        Consumption(scenario="")
