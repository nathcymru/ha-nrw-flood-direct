"""Set up, change and replace the NRW API key from the Home Assistant interface.

The key is kept in the config entry, which Home Assistant stores privately. It is
never copied into entity attributes, service responses or logs.
"""

import probatio as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

from .const import CONF_API_KEY, DOMAIN, NAME

KEY_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): selector.TextSelector(
            # Password type masks the field and stops browsers offering to save it.
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD, autocomplete="off")
        )
    }
)


def clean_key(value):
    """Return the key without stray spaces from pasting, or None when it cannot be a key."""
    key = str(value or "").strip()
    return key if key and not any(ch.isspace() for ch in key) else None


class NRWFloodFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors = {}
        if user_input is not None:
            key = clean_key(user_input.get(CONF_API_KEY))
            if key:
                return self.async_create_entry(title=NAME, data={CONF_API_KEY: key})
            errors[CONF_API_KEY] = "invalid_key"
        return self.async_show_form(step_id="user", data_schema=KEY_SCHEMA, errors=errors)

    async def async_step_import(self, import_data):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=NAME, data={})

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._replace_key("reauth_confirm", "reauth_successful", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._replace_key("reconfigure", "reconfigure_successful", user_input)

    async def _replace_key(self, step_id, reason, user_input):
        entry = (
            self._get_reauth_entry()
            if self.source == config_entries.SOURCE_REAUTH
            else self._get_reconfigure_entry()
        )
        errors = {}
        if user_input is not None:
            key = clean_key(user_input.get(CONF_API_KEY))
            if key:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_API_KEY: key}, reason=reason
                )
            errors[CONF_API_KEY] = "invalid_key"
        return self.async_show_form(step_id=step_id, data_schema=KEY_SCHEMA, errors=errors)
