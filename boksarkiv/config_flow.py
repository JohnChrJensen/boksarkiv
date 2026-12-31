"""Config flow for the Boksarkiv integration."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow


class BoksarkivConfigFlow(ConfigFlow, domain="boksarkiv"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="Boksarkiv vaskerom", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))