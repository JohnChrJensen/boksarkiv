"""Sensor platform for the Boksarkiv integration."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_BOKSER, DOMAIN, ICON, SENSOR_NAME


class BoksarkivSensor(SensorEntity):
    """Persistent box-archive sensor exposing the `bokser` list attribute."""

    _attr_should_poll = False
    _attr_icon = ICON
    _attr_name = SENSOR_NAME
    _attr_has_entity_name = False

    def __init__(self, entry: ConfigEntry) -> None:
        self._entry = entry
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}"

    async def async_added_to_hass(self) -> None:
        data = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id)
        if data is not None:
            data["sensor"] = self

    @property
    def bokser(self):
        return self._entry.options.get(CONF_BOKSER, [])

    @property
    def state(self):
        bokser = self.bokser
        filled = sum(1 for b in bokser if b.get("oppsummering"))
        return f"{filled}/{len(bokser)}"

    @property
    def extra_state_attributes(self):
        return {"bokser": self.bokser}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> bool:
    """Set up the Boksarkiv sensor platform."""
    async_add_entities([BoksarkivSensor(entry)])
    return True