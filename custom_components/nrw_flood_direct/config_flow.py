"""Set up, change and replace the NRW API keys from the Home Assistant interface.

Keys are kept in the config entry, which Home Assistant stores privately. They are
never copied into entity attributes, service responses or logs.
"""

import probatio as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

from .const import CONF_API_KEY, DOMAIN, KEY_FIELDS, NAME

# Password type masks the field and stops browsers offering to save it.
PASSWORD = selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD, autocomplete="off")
)


def keys_schema(*, require_primary, fields=KEY_FIELDS):
    """The key form. The live warnings primary key is required on setup, the rest are optional."""
    return vol.Schema(
        {
            (vol.Required if require_primary and name == CONF_API_KEY else vol.Optional)(
                name
            ): PASSWORD
            for name in fields
        }
    )


def clean_key(value):
    """Return the key without stray spaces from pasting, or None when it cannot be a key."""
    key = str(value or "").strip()
    return key if key and not any(ch.isspace() for ch in key) else None


def entered_keys(user_input, fields=KEY_FIELDS):
    """The keys the person filled in, trimmed. Blank fields are left out; a bad one maps to None."""
    return {name: clean_key(user_input[name]) for name in fields if user_input.get(name)}


class NRWFloodFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors = {}
        if user_input is not None:
            keys = entered_keys(user_input)
            if keys.get(CONF_API_KEY) and all(keys.values()):
                return self.async_create_entry(title=NAME, data=keys)
            errors["base"] = "invalid_key"
        return self.async_show_form(
            step_id="user", data_schema=keys_schema(require_primary=True), errors=errors
        )

    async def async_step_import(self, import_data):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=NAME, data={})

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._replace_keys("reauth_confirm", "reauth_successful", True, user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._replace_keys("reconfigure", "reconfigure_successful", False, user_input)

    async def _replace_keys(self, step_id, reason, require_primary, user_input):
        entry = (
            self._get_reauth_entry()
            if self.source == config_entries.SOURCE_REAUTH
            else self._get_reconfigure_entry()
        )
        errors = {}
        if user_input is not None:
            keys = entered_keys(user_input)
            if keys and all(keys.values()) and (keys.get(CONF_API_KEY) or not require_primary):
                # Fields left blank keep the key already stored.
                return self.async_update_reload_and_abort(entry, data_updates=keys, reason=reason)
            errors["base"] = "invalid_key"
        return self.async_show_form(
            step_id=step_id,
            data_schema=keys_schema(require_primary=require_primary),
            errors=errors,
        )
