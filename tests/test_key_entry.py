"""The API key is entered in Settings, masked, trimmed and never left blank."""

from custom_components.nrw_flood_direct.api import AuthError, ProviderError
from custom_components.nrw_flood_direct.config_flow import KEY_SCHEMA, clean_key


def test_clean_key_trims_pasted_spaces_and_rejects_blanks():
    assert clean_key("  abc123  ") == "abc123"
    assert clean_key("") is None
    assert clean_key(None) is None
    assert clean_key("two words") is None


def test_key_field_is_masked():
    (field,) = KEY_SCHEMA.schema.values()
    assert field.config["type"] == "password"


def test_a_rejected_key_is_its_own_error_but_still_a_provider_error():
    assert issubclass(AuthError, ProviderError)
