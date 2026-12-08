"""Run the integration inside a real Home Assistant, on a simulated meter.

The Home Assistant side of the integration (config flow, coordinator, entities)
reaches the meter through two functions of Home Assistant's ``modbus``
integration, ``async_get_unit`` and ``async_get_temporary_unit``. The tests
hand it modbus-connection's in-memory mock unit instead, so no socket, no
serial port and no ``modbus`` configuration is involved.

Those two functions only exist in Home Assistant 2026.9 and later. The
installable Home Assistant used for these tests can be older, so the names are
added to the module as placeholders; every test patches the copies the
integration imported.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from typing import Any
from unittest.mock import patch

import homeassistant.components.modbus as modbus_component
from homeassistant.core import HomeAssistant
from modbus_connection.mock import MockModbusUnit
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

for _name in ("async_get_unit", "async_get_temporary_unit"):
    if not hasattr(modbus_component, _name):
        setattr(modbus_component, _name, None)

from custom_components.eastron_sdm72d.const import (  # noqa: E402
    CONF_CONNECTION_TYPE,
    CONF_SCAN_INTERVAL,
    CONF_SLAVE_ID,
    CONNECTION_TCP,
    DOMAIN,
)

HOST = "192.168.25.10"


@pytest.fixture(autouse=True)
def _enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Let Home Assistant load custom_components/eastron_sdm72d."""


@pytest.fixture(autouse=True)
def _modbus_dependency(hass: HomeAssistant) -> None:
    """The manifest depends on ``modbus``; count it as set up without config."""
    hass.config.components.add("modbus")


@pytest.fixture
def unit(loaded_unit: MockModbusUnit) -> Iterator[MockModbusUnit]:
    """The simulated meter, wired in wherever the integration asks for a unit."""

    @asynccontextmanager
    async def temporary(*_: Any, **__: Any) -> AsyncIterator[MockModbusUnit]:
        yield loaded_unit

    with (
        patch(
            "custom_components.eastron_sdm72d.coordinator.async_get_unit",
            return_value=loaded_unit,
        ),
        patch(
            "custom_components.eastron_sdm72d.config_flow.async_get_temporary_unit",
            temporary,
        ),
    ):
        yield loaded_unit


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    """A TCP entry for the simulated meter, polled every 30 s."""
    config_entry = MockConfigEntry(
        domain=DOMAIN,
        title=f"SDM72D {HOST}",
        unique_id=f"{HOST}:502:1",
        data={
            CONF_CONNECTION_TYPE: CONNECTION_TCP,
            "host": HOST,
            "port": 502,
            CONF_SLAVE_ID: 1,
            CONF_SCAN_INTERVAL: 30,
        },
    )
    config_entry.add_to_hass(hass)
    return config_entry
