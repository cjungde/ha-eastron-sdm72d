"""Setting the integration up and publishing the simulated meter's readings."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from modbus_connection.exceptions import ModbusTimeoutError
from modbus_connection.mock import MockModbusUnit
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from ..conftest import words


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_setup_publishes_the_readings(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    await _setup(hass, entry)

    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.sdm72d_voltage_l1").state == "230.1"
    assert hass.states.get("sensor.sdm72d_active_power").state == "350.0"
    assert float(hass.states.get("sensor.sdm72d_net_energy").state) == pytest.approx(
        12345.678, abs=1e-3
    )


async def test_the_additional_sensors_start_disabled(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    await _setup(hass, entry)

    registry = er.async_get(hass)
    sensor = registry.async_get("sensor.sdm72d_apparent_power_l1")
    assert sensor is not None
    assert sensor.disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get("sensor.sdm72d_apparent_power_l1") is None


async def test_a_reading_that_is_not_a_number_is_unknown(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    unit.load_raw({"input": words({0x0000: float("nan")})})

    await _setup(hass, entry)

    assert hass.states.get("sensor.sdm72d_voltage_l1").state == "unknown"
    assert hass.states.get("sensor.sdm72d_voltage_l2").state == "229.4"


async def test_a_silent_meter_makes_setup_retry(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    unit.fail_requests(ModbusTimeoutError("no response"))

    await _setup(hass, entry)

    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_a_meter_that_drops_out_makes_the_sensors_unavailable(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    await _setup(hass, entry)
    assert hass.states.get("sensor.sdm72d_voltage_l1").state == "230.1"

    unit.fail_requests(ModbusTimeoutError("no response"))
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=31))
    await hass.async_block_till_done()

    assert hass.states.get("sensor.sdm72d_voltage_l1").state == "unavailable"


async def test_the_reset_button_is_a_disabled_config_entity(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    await _setup(hass, entry)

    button = er.async_get(hass).async_get("button.sdm72d_reset_energy_counters")
    assert button is not None
    assert button.entity_category is EntityCategory.CONFIG
    assert button.disabled_by is er.RegistryEntryDisabler.INTEGRATION
