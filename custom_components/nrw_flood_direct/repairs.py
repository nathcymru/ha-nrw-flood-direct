"""A repair that asks for a working NRW API key when the current one is rejected."""

from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from .config_flow import entered_keys, keys_schema
from .const import CONF_API_KEY, CONF_API_KEY_SECONDARY, DOMAIN, ISSUE_API_KEY_REJECTED

FIELDS = (CONF_API_KEY, CONF_API_KEY_SECONDARY)


class ApiKeyRepairFlow(RepairsFlow):
    def __init__(self, entry_id):
        self._entry_id = entry_id

    async def async_step_init(self, user_input=None):
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            keys = entered_keys(user_input, FIELDS)
            entry = self.hass.config_entries.async_get_entry(self._entry_id)
            if keys.get(CONF_API_KEY) and all(keys.values()) and entry is not None:
                self.hass.config_entries.async_update_entry(entry, data={**entry.data, **keys})
                ir.async_delete_issue(self.hass, DOMAIN, ISSUE_API_KEY_REJECTED)
                self.hass.config_entries.async_schedule_reload(entry.entry_id)
                return self.async_create_entry(data={})
            errors["base"] = "invalid_key"
        return self.async_show_form(
            step_id="confirm",
            data_schema=keys_schema(require_primary=True, fields=FIELDS),
            errors=errors,
        )


async def async_create_fix_flow(hass: HomeAssistant, issue_id, data):
    return ApiKeyRepairFlow(data["entry_id"])
