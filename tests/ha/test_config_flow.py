"""The config, options and reconfigure flows."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from modbus_connection.exceptions import (
    GatewayTargetError,
    IllegalDataAddressError,
    ModbusTimeoutError,
)
from modbus_connection.mock import MockModbusUnit
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eastron_sdm72d.const import DOMAIN

from .conftest import HOST

TCP_INPUT = {"host": "192.168.25.11", "port": 502, "slave_id": 1, "scan_interval": 60}


async def _start_tcp(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {"connection_type": "tcp"}
    )


async def test_a_reachable_meter_creates_an_entry(
    hass: HomeAssistant, unit: MockModbusUnit
) -> None:
    result = await _start_tcp(hass)
    assert result["step_id"] == "tcp"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], TCP_INPUT
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["slave_id"] == 1
    assert isinstance(result["data"]["slave_id"], int)
    assert result["result"].unique_id == "192.168.25.11:502:1"


@pytest.mark.parametrize(
    "host", ["host/with/path", "user@host", "host?x=1", "has space"]
)
async def test_a_host_that_is_not_an_address_or_name_is_refused(
    hass: HomeAssistant, unit: MockModbusUnit, host: str
) -> None:
    result = await _start_tcp(hass)

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**TCP_INPUT, "host": host}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"host": "invalid_host"}


async def test_a_serial_url_is_refused_as_serial_port(
    hass: HomeAssistant, unit: MockModbusUnit
) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"connection_type": "rtu"}
    )

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "serial_port": "socket://10.0.0.1:502",
            "baudrate": 9600,
            "parity": "N",
            "stopbits": 1,
            "slave_id": 1,
            "scan_interval": 30,
        },
    )

    assert result["errors"] == {"serial_port": "invalid_serial_port"}


@pytest.mark.parametrize(
    ("error", "key"),
    [
        (ModbusTimeoutError("silent"), "no_response"),
        (GatewayTargetError(), "invalid_slave_id"),
        (IllegalDataAddressError(), "unsupported_device"),
    ],
)
async def test_a_failed_probe_names_the_cause(
    hass: HomeAssistant, unit: MockModbusUnit, error: Exception, key: str
) -> None:
    unit.fail_requests(error)
    result = await _start_tcp(hass)

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], TCP_INPUT
    )

    assert result["errors"] == {"base": key}


async def test_the_same_meter_cannot_be_added_twice(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    result = await _start_tcp(hass)

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**TCP_INPUT, "host": HOST}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_reconfigure_moves_the_unique_id_and_the_interval(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    hass.config_entries.async_update_entry(entry, options={"scan_interval": 15})

    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"connection_type": "tcp"}
    )
    with patch.object(hass.config_entries, "async_reload", return_value=True):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], TCP_INPUT
        )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.unique_id == "192.168.25.11:502:1"
    assert entry.data["host"] == "192.168.25.11"
    # the interval entered here must win over the one stored in the options
    assert entry.options["scan_interval"] == 60


async def test_reconfigure_cannot_take_another_meters_address(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    other = MockConfigEntry(
        domain=DOMAIN,
        unique_id="192.168.25.11:502:1",
        data={
            "connection_type": "tcp",
            "host": "192.168.25.11",
            "port": 502,
            "slave_id": 1,
            "scan_interval": 30,
        },
    )
    other.add_to_hass(hass)

    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"connection_type": "tcp"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], TCP_INPUT
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert entry.unique_id == f"{HOST}:502:1"


async def test_the_options_flow_stores_interval_and_password(
    hass: HomeAssistant, entry: MockConfigEntry, unit: MockModbusUnit
) -> None:
    result = await hass.config_entries.options.async_init(entry.entry_id)

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"scan_interval": 45, "meter_password": 1234}
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {"scan_interval": 45, "meter_password": 1234}
