"""Config flow for the Boksarkiv integration."""
from __future__ import annotations

import asyncio
import logging

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_URL,
    CONF_SCAN_INTERVAL,
    CONF_URL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL, default=DEFAULT_URL): cv.string,
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): cv.positive_int,
    }
)


class BoksarkivConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the user config step for Boksarkiv."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial (and only) user step."""
        errors = {}
        if user_input is not None:
            url = user_input[CONF_URL]
            # Validate that the publisher is reachable and returns a sane payload.
            session = async_get_clientsession(self.hass)
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status != 200:
                        raise ValueError(f"HTTP {resp.status}")
                    data = await resp.json(content_type=None)
                    if not isinstance(data, dict) or "bokser" not in data:
                        raise ValueError("unexpected payload")
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
                _LOGGER.warning("Boksarkiv config validation failed: %s", err)
                errors = {"base": "cannot_connect"}
            else:
                await self.async_set_unique_id("boksarkiv_vaskerom")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Boksarkiv vaskerom",
                    data={
                        CONF_URL: url,
                        CONF_SCAN_INTERVAL: user_input.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                    },
                )
        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )