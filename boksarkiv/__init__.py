"""The Boksarkiv integration — persistent box-archive sensor.

Creates `sensor.boksarkiv_vaskerom` with a custom `bokser` attribute that
survives Home Assistant restarts. The box data is stored in the config entry
options (persisted by HA to .storage) and pushed via the `update_boks` service.
"""
from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import CONF_BOKSER, DOMAIN, SERVICE_UPDATE_BOKSER

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[str] = ["sensor"]

UPDATE_BOKSER_SCHEMA = vol.Schema({vol.Required("bokser"): cv.ensure_list})


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {"entry": entry, "sensor": None}

    if not hass.services.has_service(DOMAIN, SERVICE_UPDATE_BOKSER):
        async def _handle_update_boks(call: ServiceCall) -> None:
            bokser = call.data["bokser"]
            entries = hass.config_entries.async_entries(DOMAIN)
            if not entries:
                raise ValueError("No boksarkiv config entry found")
            target = entries[0]
            # Persist the box list into the entry options -> survives restart.
            hass.config_entries.async_update_entry(
                target, options={CONF_BOKSER: bokser}
            )
            sensor = hass.data[DOMAIN].get(target.entry_id, {}).get("sensor")
            if sensor is not None:
                sensor.async_write_ha_state()
            _LOGGER.info("Boksarkiv updated with %d bokser", len(bokser))

        hass.services.async_register(
            DOMAIN,
            SERVICE_UPDATE_BOKSER,
            _handle_update_boks,
            schema=UPDATE_BOKSER_SCHEMA,
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)