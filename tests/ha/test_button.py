"""The reset button: password, writes, and what a failure looks like."""

from __future__ import annotations

import struct

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from modbus_connection.exceptions import ModbusTimeoutError
from modbus_connection.mock import MockModbusUnit, WriteEvent
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

BUTTON = "button.sdm72d_reset_energy_counters"
KPPA = 0x000E
RESET = 0xF010


async def _setup_with_button(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Set up, enable the (disabled by default) button, and reload."""
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    er.async_get(hass).async_update_entity(BUTTON, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()


async def _press(hass: HomeAssistant) -> None:
    await hass.services.async_call(
        "button", "press", {"entity_id": BUTTON}, blocking=True
    )


async def test_pressing_unlocks_with_the_factory_password_then_resets(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    await _setup_with_button(hass, entry)
    seen: list[WriteEvent] = []
    unit.on_write(seen.append)

    await _press(hass)

    assert [event.address for event in seen] == [KPPA, RESET]
    assert struct.unpack(">f", struct.pack(">HH", *seen[0].values))[0] == 1000.0
    assert seen[1].values == [0x0003]


async def test_the_password_from_the_options_is_used(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    hass.config_entries.async_update_entry(entry, options={"meter_password": 4242})
    await _setup_with_button(hass, entry)
    seen: list[WriteEvent] = []
    unit.on_write(seen.append)

    await _press(hass)

    assert struct.unpack(">f", struct.pack(">HH", *seen[0].values))[0] == 4242.0


async def test_a_refused_unlock_is_shown_as_an_error(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    await _setup_with_button(hass, entry)
    unit.fail_write(KPPA, ModbusTimeoutError("no response"))

    with pytest.raises(HomeAssistantError, match="meter password"):
        await _press(hass)


async def test_the_button_is_unavailable_while_the_meter_is_down(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    await _setup_with_button(hass, entry)
    assert hass.states.get(BUTTON).state != "unavailable"

    unit.fail_requests(ModbusTimeoutError("no response"))
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=31))
    await hass.async_block_till_done()

    assert hass.states.get(BUTTON).state == "unavailable"
