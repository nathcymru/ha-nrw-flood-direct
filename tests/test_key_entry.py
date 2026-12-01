"""The API keys are entered in Settings, masked, trimmed and never left blank."""

from custom_components.nrw_flood_direct.api import AuthError, ProviderError
from custom_components.nrw_flood_direct.config_flow import clean_key, entered_keys, keys_schema
from custom_components.nrw_flood_direct.const import KEY_FIELDS


def test_clean_key_trims_pasted_spaces_and_rejects_blanks():
    assert clean_key("  abc123  ") == "abc123"
    assert clean_key("") is None
    assert clean_key(None) is None
    assert clean_key("two words") is None


def test_every_key_field_is_masked():
    schema = keys_schema(require_primary=True)
    assert len(schema.schema) == len(KEY_FIELDS)
    for field in schema.schema.values():
        assert field.config["type"] == "password"


def test_only_the_live_warnings_primary_key_is_required_on_setup():
    required = [
        str(k) for k in keys_schema(require_primary=True).schema if type(k).__name__ == "Required"
    ]
    assert required == ["api_key"]
    assert not [
        k for k in keys_schema(require_primary=False).schema if type(k).__name__ == "Required"
    ]


def test_blank_fields_are_left_out_and_values_trimmed():
    assert entered_keys({"api_key": " k1 ", "api_key_secondary": ""}) == {"api_key": "k1"}
    assert entered_keys({"api_key": "bad key"}) == {"api_key": None}


def test_a_rejected_key_is_its_own_error_but_still_a_provider_error():
    assert issubclass(AuthError, ProviderError)
