"""DataUpdateCoordinator for the Eastron SDM72D."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.components.modbus import async_get_unit
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from modbus_connection.exceptions import ModbusError

from .connection import params_from_entry_data
from .const import (
    CONF_METER_PASSWORD,
    CONF_SCAN_INTERVAL,
    CONF_SLAVE_ID,
    DEFAULT_METER_PASSWORD,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .meter import SDM72DMeter

_LOGGER = logging.getLogger(__name__)

# The meter reports full float precision; the sensors have always published
# four decimals. Kept here rather than in the device library, where rounding a
# measurement to taste would be the wrong layer, and kept at four so the states
# recorded before this rewrite and after it are the same strings.
_PRECISION = 4

#: Per-request timeout floor for this unit. `modbus_connection`'s own default
#: is 10 s, which is not generous on a SHARED connection: requests from every
#: consumer on the endpoint queue behind one lock, so waiting time adds up
#: rather than overlapping. The poll interval is configurable down to 5 s, and this
#: meter shares its RS485 gateway with the heat pump, so it is the tightest
#: schedule on the line. An
#: answer that arrives after the client gave up on it does not vanish — it is
#: read as the reply to the NEXT request and shows up as `Received unexpected
#: response with Transaction ID`, followed by a dropped link. That exact line
#: stood in the log on 04.09.2026, back when two sockets shared the gateway;
#: sharing the connection removes that cause but not this one.
#:
#: `require_timeout` raises the timeout of the whole LINK to at least this
#: value — it resolves to the maximum over all units on it, so the call is a
#: floor and not an assignment, and setting it here does not shorten anyone
#: else's. Raising it drops the current connection so the new value takes
#: effect at once, which is why this is called once at setup and never again.
_REQUEST_TIMEOUT = 20.0

# The measurements published as sensors, in the order the register map lists
# them. Every name is an attribute of the library's measurement component; the
# strings double as the coordinator data keys the sensor descriptions look up,
# so they must not be renamed — the entity unique_ids are built from them.
DATA_KEYS: tuple[str, ...] = (
    "voltage_l1",
    "voltage_l2",
    "voltage_l3",
    "current_l1",
    "current_l2",
    "current_l3",
    "power_l1",
    "power_l2",
    "power_l3",
    "apparent_power_l1",
    "apparent_power_l2",
    "apparent_power_l3",
    "reactive_power_l1",
    "reactive_power_l2",
    "reactive_power_l3",
    "power_factor_l1",
    "power_factor_l2",
    "power_factor_l3",
    "voltage_l1_l2",
    "voltage_l2_l3",
    "voltage_l3_l1",
    "avg_line_voltage",
    "avg_voltage",
    "avg_current",
    "sum_current",
    "total_power",
    "total_va",
    "total_var",
    "power_factor",
    "frequency",
    "import_power",
    "export_power",
    "import_energy",
    "export_energy",
    "neutral_current",
    "total_energy",
    "total_reactive_energy",
    "resettable_total",
    "resettable_import",
    "resettable_export",
    "net_energy",
)


class SDM72DCoordinator(DataUpdateCoordinator[dict[str, float]]):
    """Polls the SDM72D at a fixed interval and distributes data to sensors."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Take a unit on a shared connection and wrap it in a meter.

        Asking for the unit performs no I/O, so a meter that is powered down or
        behind a dead gateway does not stop the entry setting up. The first read
        opens the link and a dropped link reopens on the next request, which is
        why nothing here reconnects or reloads the entry by hand.
        """
        self._entry = entry
        unit = async_get_unit(
            hass,
            entry,
            params_from_entry_data(dict(entry.data)),
            int(entry.data[CONF_SLAVE_ID]),
        )
        unit.require_timeout(_REQUEST_TIMEOUT)
        self.meter = SDM72DMeter(
            unit,
            password=float(
                entry.options.get(CONF_METER_PASSWORD, DEFAULT_METER_PASSWORD)
            ),
        )

        scan_interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, float]:
        """Read every measurement in as few requests as the meter allows."""
        try:
            await self.meter.async_update()
        except ModbusError as exc:
            raise UpdateFailed(f"Modbus communication error: {exc}") from exc

        measurements = self.meter.measurements
        # "+ 0.0" turns the -0.0 the meter reports for an idle direction into 0.0
        return {
            key: round(getattr(measurements, key), _PRECISION) + 0.0
            for key in DATA_KEYS
        }
