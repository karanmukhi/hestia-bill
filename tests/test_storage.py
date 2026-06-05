import numpy as np
import pytest
from hestia.storage import Storage


def test_self_consumption_schedule_shape():
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0)
    schedule = s.get_self_consumption_schedule(np.full(48, 0.2), np.zeros(48))
    assert schedule.shape == (48,)


def test_self_consumption_discharges_into_deficit():
    # Full battery, no generation → should discharge to cover demand
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=10.0)
    schedule = s.get_self_consumption_schedule(np.full(48, 0.2), np.zeros(48))
    assert np.all(schedule <= 0.0)   # discharging or idle
    assert np.any(schedule < 0.0)    # confirm actual discharging occurred


def test_self_consumption_charges_from_surplus():
    # Empty battery, no consumption → should charge from surplus generation
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=0.0)
    schedule = s.get_self_consumption_schedule(np.zeros(48), np.full(48, 0.1))
    assert np.any(schedule > 0.0)


def test_self_consumption_respects_energy_capacity():
    s = Storage(energy_capacity_kwh=5.0, power_capacity_kw=10.0, initial_soc_kwh=0.0)
    schedule = s.get_self_consumption_schedule(np.zeros(48), np.full(48, 1.0))
    total_charged = schedule[schedule > 0].sum()
    assert total_charged <= 5.0 + 1e-9


def test_self_consumption_respects_power_limit():
    s = Storage(energy_capacity_kwh=100.0, power_capacity_kw=2.0, initial_soc_kwh=0.0)
    max_per_period = 2.0 * 0.5  # kW × 0.5 h = 1.0 kWh
    schedule = s.get_self_consumption_schedule(np.zeros(48), np.full(48, 5.0))
    assert np.all(np.abs(schedule) <= max_per_period + 1e-9)


def test_default_initial_soc_is_half_capacity():
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0)
    assert s.initial_soc_kwh == 5.0


def test_storage_rejects_non_positive_energy_capacity():
    with pytest.raises(ValueError):
        Storage(energy_capacity_kwh=0.0, power_capacity_kw=5.0)


def test_storage_rejects_non_positive_power_capacity():
    with pytest.raises(ValueError):
        Storage(energy_capacity_kwh=10.0, power_capacity_kw=0.0)


def test_storage_rejects_initial_soc_above_capacity():
    with pytest.raises(ValueError):
        Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=15.0)


def test_storage_rejects_negative_initial_soc():
    with pytest.raises(ValueError):
        Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=-1.0)


def test_self_consumption_schedule_rejects_wrong_length_inputs():
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0)
    with pytest.raises(ValueError):
        s.get_self_consumption_schedule(np.full(24, 0.2), np.zeros(48))


def test_optimal_schedule_shape():
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0)
    schedule = s.get_optimal_schedule(
        np.full(48, 0.2), np.zeros(48),
        np.full(48, 24.5), np.full(48, 15.0),
    )
    assert schedule.shape == (48,)


def test_optimal_schedule_respects_power_limit():
    s = Storage(energy_capacity_kwh=100.0, power_capacity_kw=2.0)
    schedule = s.get_optimal_schedule(
        np.full(48, 0.2), np.zeros(48),
        np.full(48, 24.5), np.full(48, 15.0),
    )
    max_per_period = 2.0 * 0.5
    assert np.all(np.abs(schedule) <= max_per_period + 1e-6)


def test_optimal_schedule_respects_soc_bounds():
    s = Storage(energy_capacity_kwh=5.0, power_capacity_kw=10.0, initial_soc_kwh=2.0)
    schedule = s.get_optimal_schedule(
        np.full(48, 0.1), np.zeros(48),
        np.full(48, 24.5), np.full(48, 15.0),
    )
    soc = 2.0 + np.cumsum(schedule)
    assert np.all(soc >= -1e-6)
    assert np.all(soc <= 5.0 + 1e-6)


def test_optimal_schedule_cheaper_than_no_storage_on_tou_tariff():
    # Cheap overnight (periods 0-11): 7p; peak (12-47): 24.5p
    import_rates = np.full(48, 24.5)
    import_rates[:12] = 7.0
    export_rates = np.full(48, 15.0)

    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0, initial_soc_kwh=0.0)
    consumption = np.full(48, 0.2)
    generation = np.zeros(48)

    schedule = s.get_optimal_schedule(consumption, generation, import_rates, export_rates)

    from hestia.tariffs.base import BaseTariff
    tariff = BaseTariff(import_rates, export_rates, 61.0)
    cost_with = tariff.calculate_cost(consumption, generation, schedule)
    cost_without = tariff.calculate_cost(consumption, generation, np.zeros(48))
    assert cost_with <= cost_without + 1e-6


def test_optimal_schedule_rejects_wrong_length_inputs():
    s = Storage(energy_capacity_kwh=10.0, power_capacity_kw=5.0)
    with pytest.raises(ValueError):
        s.get_optimal_schedule(np.full(24, 0.2), np.zeros(48), np.full(48, 24.5), np.full(48, 15.0))
