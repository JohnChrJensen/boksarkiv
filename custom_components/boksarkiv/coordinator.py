"""Support for the Boksarkiv data coordinator."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class BoksarkivCoordinator(DataUpdateCoordinator):
    """Fetch the bokser payload from the Boksarkiv publisher over HTTP."""

    def __init__(self, hass: HomeAssistant, url: str, scan_interval: int) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.url = url

    async def _async_update_data(self) -> dict:
        """Fetch and validate the publisher payload."""
        session = async_get_clientsession(self.hass)
        timeout = aiohttp.ClientTimeout(total=10)
        try:
            async with session.get(self.url, timeout=timeout) as resp:
                if resp.status != 200:
                    raise UpdateFailed(f"Publisher returned HTTP {resp.status}")
                data = await resp.json(content_type=None)
        except UpdateFailed:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise UpdateFailed(
                f"Could not reach the Boksarkiv publisher at {self.url}: {err}"
            ) from err

        if not isinstance(data, dict) or "bokser" not in data:
            raise UpdateFailed("Publisher returned an unexpected payload (no 'bokser')")
        return data