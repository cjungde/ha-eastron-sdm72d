"""The mapping from stored config-entry data to connection parameters."""

from __future__ import annotations

from modbus_connection import ModbusSerialParams, ModbusTcpParams
from modbus_connection.exceptions import (
    GatewayPathUnavailableError,
    GatewayTargetError,
    IllegalDataAddressError,
    IllegalFunctionError,
    ModbusConnectionError,
    ModbusTimeoutError,
)
import pytest

from .conftest import load_module

params_from_entry_data = load_module("connection").params_from_entry_data


def test_tcp_asks_for_no_framer() -> None:
    """Plain Modbus TCP has one framing, so the library needs no argument."""
    params = params_from_entry_data(
        {"connection_type": "tcp", "host": "192.168.1.50", "port": 502}
    )

    assert params == ModbusTcpParams(host="192.168.1.50", port=502)


def test_tcp_rtu_becomes_a_serial_link_on_a_socket() -> None:
    """A transparent serial-to-Ethernet gateway tunnels raw RTU frames."""
    params = params_from_entry_data(
        {"connection_type": "tcp_rtu", "host": "192.168.1.50", "port": 8899}
    )

    assert params == ModbusSerialParams(
        device="socket://192.168.1.50:8899", baudrate=115200, framer="rtu"
    )


def test_tcp_rtu_brackets_an_ipv6_host() -> None:
    params = params_from_entry_data({"connection_type": "tcp_rtu", "host": "fd00::10"})

    assert params.device == "socket://[fd00::10]:502"


def test_the_two_tcp_framings_do_not_compare_equal() -> None:
    """One socket cannot carry both framings, so they must not share a connection."""
    plain = params_from_entry_data({"connection_type": "tcp", "host": "192.168.1.50"})
    tunnelled = params_from_entry_data(
        {"connection_type": "tcp_rtu", "host": "192.168.1.50"}
    )

    assert plain != tunnelled


def test_serial_carries_the_line_settings() -> None:
    params = params_from_entry_data(
        {
            "connection_type": "rtu",
            "serial_port": "/dev/ttyUSB0",
            "baudrate": 19200,
            "parity": "E",
            "stopbits": 2,
        }
    )

    assert isinstance(params, ModbusSerialParams)
    assert params.device == "/dev/ttyUSB0"
    assert (params.baudrate, params.parity, params.stopbits) == (19200, "E", 2)
    assert (params.bytesize, params.framer) == (8, "rtu")


def test_serial_falls_back_to_the_documented_defaults() -> None:
    """An entry written before a setting existed still has to open."""
    params = params_from_entry_data(
        {"connection_type": "rtu", "serial_port": "/dev/ttyUSB0"}
    )

    assert (params.baudrate, params.parity, params.stopbits) == (9600, "N", 1)


def test_a_missing_connection_type_is_treated_as_tcp() -> None:
    """The oldest entries predate the connection-type option."""
    params = params_from_entry_data({"host": "192.168.1.50"})

    assert params == ModbusTcpParams(host="192.168.1.50", port=502)


probe_error_key = load_module("connection").probe_error_key


def test_a_gateway_that_reaches_no_meter_means_a_wrong_slave_id() -> None:
    assert probe_error_key(GatewayTargetError()) == "invalid_slave_id"
    assert probe_error_key(GatewayPathUnavailableError()) == "invalid_slave_id"


def test_an_unit_without_the_register_is_not_an_sdm72d() -> None:
    assert probe_error_key(IllegalDataAddressError()) == "unsupported_device"
    assert probe_error_key(IllegalFunctionError()) == "unsupported_device"


def test_silence_is_reported_as_no_response() -> None:
    assert probe_error_key(ModbusTimeoutError()) == "no_response"
    assert probe_error_key(TimeoutError()) == "no_response"


def test_a_dead_link_is_a_connection_failure() -> None:
    assert probe_error_key(ModbusConnectionError()) == "cannot_connect"


def test_an_unrelated_error_is_left_for_the_caller() -> None:
    assert probe_error_key(ValueError("boom")) is None


_connection = load_module("connection")
is_valid_host = _connection.is_valid_host
is_valid_serial_port = _connection.is_valid_serial_port


@pytest.mark.parametrize(
    "host",
    ["192.168.25.10", "meter.local", "gateway", "my-gw.example.org", "::1", "fe80::1"],
)
def test_hosts_that_are_addresses_or_names_are_accepted(host: str) -> None:
    assert is_valid_host(host)


@pytest.mark.parametrize(
    "host",
    [
        "",
        "host/with/path",
        "host?logging=debug",
        "user@host",
        "host:502",
        "-leading-hyphen",
        "has space",
        "a" * 64 + ".example",
        "[::1]",
    ],
)
def test_hosts_that_could_alter_a_url_are_rejected(host: str) -> None:
    assert not is_valid_host(host)


@pytest.mark.parametrize(
    "port",
    ["/dev/ttyUSB0", "/dev/serial/by-id/usb-FTDI_FT232R-if00-port0", "COM3"],
)
def test_device_nodes_and_com_ports_are_accepted(port: str) -> None:
    assert is_valid_serial_port(port)


@pytest.mark.parametrize(
    "port",
    [
        "",
        "ttyUSB0",
        "socket://10.0.0.1:502",
        "rfc2217://host:2217",
        "/dev/../etc/passwd",
        "/etc/passwd",
        "/dev/tty USB",
    ],
)
def test_other_serial_ports_are_rejected(port: str) -> None:
    assert not is_valid_serial_port(port)
