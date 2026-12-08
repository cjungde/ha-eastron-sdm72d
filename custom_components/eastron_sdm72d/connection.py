"""Translate stored config-entry data into Modbus connection parameters.

Deliberately free of Home Assistant imports: the mapping from what the config
flow stored to what the bus needs is pure data, and keeping it here lets the
test suite cover all three connection types without a Home Assistant install.
"""

from __future__ import annotations

import ipaddress
import re
from typing import Any

from modbus_connection import ModbusSerialParams, ModbusTcpParams
from modbus_connection.exceptions import (
    GatewayPathUnavailableError,
    GatewayTargetError,
    IllegalDataAddressError,
    IllegalFunctionError,
    ModbusError,
)

from .const import (
    CONF_BAUDRATE,
    CONF_CONNECTION_TYPE,
    CONF_PARITY,
    CONF_SERIAL_PORT,
    CONF_STOPBITS,
    CONNECTION_TCP,
    CONNECTION_TCP_RTU,
    DEFAULT_BAUDRATE,
    DEFAULT_PARITY,
    DEFAULT_PORT,
    DEFAULT_STOPBITS,
)

# A DNS name: dot-separated labels of letters, digits and inner hyphens.
_HOSTNAME = re.compile(
    r"(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*"
)
# A device node (Linux, macOS) or a Windows COM port; no URL schemes such as
# ``socket://`` or ``rfc2217://``, which the TCP types already cover.
_SERIAL_PORT = re.compile(r"(?:/dev/[A-Za-z0-9_.:/-]+|COM[0-9]+)")

# Line speed assumed for RTU frames tunnelled over TCP; see the tcp_rtu branch.
_SOCKET_BAUDRATE = 115200


def params_from_entry_data(
    data: dict[str, Any],
) -> ModbusTcpParams | ModbusSerialParams:
    """Build the connection parameters an entry's stored data describes.

    The three connection types the config flow offers map one to one:

    * ``tcp``     — Modbus TCP, MBAP framing
    * ``tcp_rtu`` — RTU frames tunnelled over TCP by a transparent
      serial-to-Ethernet gateway, which needs the same socket but RTU framing
    * ``rtu``     — a serial line

    Entries written before the integration moved to a shared connection are
    read as they stand; nothing about the stored shape had to change.
    """
    connection_type = data.get(CONF_CONNECTION_TYPE, CONNECTION_TCP)

    if connection_type == CONNECTION_TCP_RTU:
        # An RTU frame over a socket is a serial link on a socket transport,
        # which is what the library asks for since modbus-connection 4.12.
        # The line speed is the one the library itself assumed for this case:
        # high enough to land on the 1.75 ms inter-frame floor. The socket
        # ignores the line settings, so nothing about the gateway is implied.
        host = data["host"]
        address = f"[{host}]" if ":" in host else host
        return ModbusSerialParams(
            device=f"socket://{address}:{data.get('port', DEFAULT_PORT)}",
            baudrate=_SOCKET_BAUDRATE,
            framer="rtu",
        )

    if connection_type == CONNECTION_TCP:
        return ModbusTcpParams(host=data["host"], port=data.get("port", DEFAULT_PORT))

    return ModbusSerialParams(
        device=data[CONF_SERIAL_PORT],
        baudrate=data.get(CONF_BAUDRATE, DEFAULT_BAUDRATE),
        parity=data.get(CONF_PARITY, DEFAULT_PARITY),
        stopbits=data.get(CONF_STOPBITS, DEFAULT_STOPBITS),
        bytesize=8,
        framer="rtu",
    )


def probe_error_key(error: BaseException) -> str | None:
    """Name the config-flow error for a failed probe read, or None if unrelated.

    Where in the chain the failure happened says what to check:

    * a gateway exception (0x0A/0x0B) — the gateway answered but no meter
      answered behind it, so the slave id is wrong
    * illegal address/function — the unit answered but does not have the
      register the probe asks for, so it is some other device
    * a timeout — nothing answered at all: address, wiring, baud rate or, on a
      serial line, the slave id (a wrong id is indistinguishable from silence)
    * any other Modbus error — the link itself failed
    """
    if isinstance(error, GatewayTargetError | GatewayPathUnavailableError):
        return "invalid_slave_id"
    if isinstance(error, IllegalDataAddressError | IllegalFunctionError):
        return "unsupported_device"
    if isinstance(error, TimeoutError):
        return "no_response"
    if isinstance(error, ModbusError):
        return "cannot_connect"
    return None


def is_valid_host(host: str) -> bool:
    """Accept an IP address or a DNS name, nothing that could alter a URL.

    The TCP-over-RTU type builds ``socket://host:port`` for pyserial, so a host
    carrying ``/``, ``?`` or ``@`` would change what that URL means.
    """
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return _HOSTNAME.fullmatch(host) is not None
    return True


def is_valid_serial_port(port: str) -> bool:
    """Accept a device node or COM port; reject URL schemes and path tricks."""
    return _SERIAL_PORT.fullmatch(port) is not None and ".." not in port.split("/")
