import numpy as np
import pytest
from hestia.tariffs.base import BaseTariff
from hestia.tariffs.flat import FlatTariff
from hestia.tariffs.presets import (
    octopus_12m_fixed,
    flexible_octopus,
    eon_next_flex,
    intelligent_octopus_go,
    agile_octopus,
    octopus_flux,
)


def test_octopus_12m_fixed_returns_flat_tariff():
    assert isinstance(octopus_12m_fixed(), FlatTariff)


def test_flexible_octopus_returns_flat_tariff():
    assert isinstance(flexible_octopus(), FlatTariff)


def test_eon_next_flex_returns_flat_tariff():
    assert isinstance(eon_next_flex(), FlatTariff)


def test_intelligent_octopus_go_cheap_periods():
    # Cheap rate: 23:30 (period 47) and 00:00-05:30 (periods 0-10)
    t = intelligent_octopus_go(cheap_rate=7.0, standard_rate=24.5)
    cheap_periods = list(range(0, 11)) + [47]
    standard_periods = list(range(11, 47))
    assert np.all(t.import_rates[cheap_periods] == 7.0)
    assert np.all(t.import_rates[standard_periods] == 24.5)


def test_intelligent_octopus_go_rates_shape():
    t = intelligent_octopus_go()
    assert t.import_rates.shape == (48,)
    assert t.export_rates.shape == (48,)


def test_agile_octopus_accepts_custom_import_rates():
    rates = np.linspace(10.0, 50.0, 48)
    t = agile_octopus(import_rates=rates)
    assert np.allclose(t.import_rates, rates)


def test_agile_octopus_flat_export():
    rates = np.full(48, 25.0)
    t = agile_octopus(import_rates=rates, export_rate=15.0)
    assert np.all(t.export_rates == 15.0)


def test_octopus_flux_uses_provided_import_and_export_rates():
    import_rates = np.linspace(10.0, 30.0, 48)
    export_rates = np.linspace(5.0, 20.0, 48)
    t = octopus_flux(import_rates=import_rates, export_rates=export_rates)
    assert np.allclose(t.import_rates, import_rates)
    assert np.allclose(t.export_rates, export_rates)


def test_flexible_octopus_default_rates():
    t = flexible_octopus()
    assert np.all(t.import_rates == 24.5)
    assert np.all(t.export_rates == 15.0)
    assert t.standing_charge_p_day == 61.0


def test_eon_next_flex_default_rates():
    t = eon_next_flex()
    assert np.all(t.import_rates == 24.5)
    assert np.all(t.export_rates == 15.0)
    assert t.standing_charge_p_day == 61.0


def test_octopus_12m_fixed_default_rates():
    t = octopus_12m_fixed()
    assert np.all(t.import_rates == 24.5)
    assert np.all(t.export_rates == 15.0)
    assert t.standing_charge_p_day == 61.0
