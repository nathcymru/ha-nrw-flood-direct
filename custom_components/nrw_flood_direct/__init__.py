"""NRW flood warnings with explicit coverage; the API key is set in Settings."""

from dataclasses import dataclass

import probatio as vol
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.reload import async_integration_yaml_config

from .api import Client, ProviderError, StateStore
from .const import CONF_API_KEY, CONF_API_KEY_SECONDARY, DOMAIN, NAME
from .coordinator import FloodCoordinator
from .model import DataError, scope

PLATFORMS = [Platform.SENSOR]


def validate_scope(config):
    try:
        scope(config)
    except DataError as err:
        raise vol.Invalid(str(err)) from None
    return config


CONFIG_SCHEMA = vol.Schema(
    {
        vol.Optional(DOMAIN): vol.All(
            vol.Schema(
                {
                    vol.Optional("api_key"): cv.string,
                    vol.Optional("mode", default="home"): vol.In(
                        ("home", "area_codes", "all_wales")
                    ),
                    vol.Optional("area_codes", default=[]): vol.All(cv.ensure_list, [cv.string]),
                    vol.Optional("area_label", default="Selected flood areas"): cv.string,
                }
            ),
            validate_scope,
        )
    },
    extra=vol.ALLOW_EXTRA,
)


@dataclass
class Runtime:
    client: Client
    coordinator: FloodCoordinator


def register_flood_areas_action(hass):
    """Expose the outline of each flood area with a warning or alert in force for the home."""
    if hass.services.has_service(DOMAIN, "get_flood_areas"):
        return

    async def get_flood_areas(call):
        entries = hass.config_entries.async_entries(DOMAIN)
        runtime = getattr(entries[0], "runtime_data", None) if entries else None
        if runtime is None:
            raise ServiceValidationError("Flood warnings are not configured")
        coordinator = runtime.coordinator
        summary = coordinator.warnings()
        areas = coordinator.home_areas
        if summary is None or areas is None:
            return {"available": False, "areas": {}}
        outlines = areas.outlines
        return {
            "available": True,
            "home": {"latitude": hass.config.latitude, "longitude": hass.config.longitude},
            "areas": {
                row["area_code"]: outlines[row["area_code"]]
                for row in summary["warnings"]
                if row["area_code"] in outlines
            },
        }

    hass.services.async_register(
        DOMAIN, "get_flood_areas", get_flood_areas, supports_response=SupportsResponse.ONLY
    )


async def async_setup(hass, config):
    register_flood_areas_action(hass)
    if DOMAIN in config:
        hass.async_create_task(
            hass.config_entries.flow.async_init(
                DOMAIN,
                context={"source": SOURCE_IMPORT},
                data={"name": NAME},
            )
        )
    return True


async def async_setup_entry(hass, entry: ConfigEntry):
    yaml = await async_integration_yaml_config(hass, DOMAIN)
    # Area selection can still come from YAML; without it the home location is used.
    config = dict(yaml[DOMAIN]) if yaml and DOMAIN in yaml else {"mode": "home"}
    yaml_key = config.pop("api_key", "")
    # The key set in Settings wins; a key in YAML secrets keeps working for older setups.
    key = entry.data.get(CONF_API_KEY) or yaml_key
    if not key:
        raise ConfigEntryAuthFailed("The NRW API key is not set")
    secondary = entry.data.get(CONF_API_KEY_SECONDARY)
    store = StateStore(hass)
    try:
        await store.load()
        # A replaced key is tried at once rather than after the old key's wait.
        await store.use_keys([key, secondary or ""])
        client = Client(async_get_clientsession(hass), store, key, secondary)
        coordinator = FloodCoordinator(hass, entry, client, config)
    except (ProviderError, DataError) as err:
        raise ConfigEntryError(str(err)) from None
    entry.runtime_data = Runtime(client, coordinator)
    try:
        # Failed data stays visible as unavailable entities and status, not zero.
        await coordinator.async_refresh()
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        await coordinator.async_shutdown()
        raise
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
