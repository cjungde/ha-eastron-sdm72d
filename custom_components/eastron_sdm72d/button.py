"""Button platform for Eastron SDM72D — reset resettable energy counters."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from modbus_connection.exceptions import ModbusError

from .const import DOMAIN
from .coordinator import SDM72DCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: SDM72DCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SDM72DResetButton(coordinator, entry)])


class SDM72DResetButton(CoordinatorEntity[SDM72DCoordinator], ButtonEntity):
    """Resets the SDM72D resettable import/export/net energy counters.

    A configuration entity that is off until enabled: one press clears the
    counters for good, so it should not sit on a dashboard or be reachable
    from a voice assistant by default.
    """

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False
    _attr_name = "Reset Energy Counters"
    _attr_icon = "mdi:counter"

    def __init__(self, coordinator: SDM72DCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_reset_energy"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="SDM72D",
            manufacturer="Eastron",
            model="SDM72D-M-2",
        )

    async def async_press(self) -> None:
        """Unlock key-parameter programming, then clear the counters.

        The two-step sequence and the meter's silence on the write-only reset
        register are the device library's business; a refused unlock surfaces
        here, because the counters would then still be standing.
        """
        try:
            await self.coordinator.meter.async_reset_energy()
        except ModbusError as exc:
            raise HomeAssistantError(
                f"SDM72D reset failed (is the meter password in the options correct?): {exc}"
            ) from exc

        _LOGGER.info("SDM72D resettable energy counters reset")
        await self.coordinator.async_request_refresh()
