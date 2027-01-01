"""The Boksarkiv sensor platform."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class BoksarkivSensor(CoordinatorEntity, SensorEntity):
    """Sensor representing the Vaskerom box archive (persistent, HA-owned)."""

    _attr_has_entity_name = False
    _attr_icon = "mdi:archive-search"

    def __init__(self, coordinator, entry_id: str) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator)
        self._attr_name = "Boksarkiv vaskerom"
        # Match the pre-existing entity's unique_id pattern (boksarkiv_<entry_id>)
        # so HA reuses the existing registry entry and keeps the stable entity_id
        # sensor.boksarkiv_vaskerom across the switch (no _2 duplicate).
        self._attr_unique_id = f"{DOMAIN}_{entry_id}"

    @property
    def native_value(self):
        """Return the filled/total state, e.g. '16/16'."""
        data = self.coordinator.data
        if not data:
            return None
        return data.get("state")

    @property
    def extra_state_attributes(self):
        """Expose the bokser list as a custom attribute."""
        data = self.coordinator.data
        if not data:
            return {}
        return {"bokser": data.get("bokser", [])}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Boksarkiv sensor from a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([BoksarkivSensor(coordinator, entry.entry_id)])