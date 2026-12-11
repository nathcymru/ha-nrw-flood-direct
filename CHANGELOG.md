# Changelog

## 0.2.2 — 11 December 2026

- **Security notice:** Update Home Assistant Core immediately if you run 2026.12.1 or earlier. Upgrade to 2026.12.2 or later. Updating this integration alone does not patch Home Assistant Core. See the [official security alert](https://alerts.home-assistant.io/alerts/orjson/).
- Update the Core and Pillow versions used in CI and development. Integration runtime requirements are unchanged.

## 0.2.1 — 1 December 2026

- Show one repair, not two, when NRW rejects the key. The repair asks for the new key and reloads the integration.
- Try a replaced key at once. The wait left over from the old key's last request no longer delays the new one, so the error clears straight after the key is saved.
- Name the key fields exactly as the NRW API portal does, and add an optional secondary key for the live warnings API, used automatically if the primary key is rejected.
- Add optional, reserved fields for the 5-day Flood Risk for Wales API keys.
- Add guidance on where to roll keys and how to change them under Reconfigure.

## 0.2.0 — 1 December 2026

- Add the API key to the Settings interface: a masked field on setup, Reconfigure to replace it, and a reauthentication prompt. The key is stored in the private config entry; a key in YAML secrets still works as a fallback.
- Raise a fixable repair, and start reauthentication, when NRW rejects the key. The repair clears once a working key is entered.
- Make `api_key` and `mode` optional in YAML (`mode` defaults to `home`).
- Replace the icon with the supplied artwork.

## 0.1.1 — 28 October 2026

- Treat a successful complete empty home-area lookup as a valid selection. A fresh successful warning feed now produces `none` and zero counts when no warnings match, instead of unavailable sensors.
- Report the separate polygon-selection diagnostic as `no_matching_areas`, replacing `outside_known_areas`. Remove wording that equated an empty selection with missing NRW service coverage.
- Select nationwide warnings only for explicit `all_wales` scope. An empty home selection never becomes a national wildcard.
- Keep failed, unresolved and stale data unavailable. Add regressions for empty selection, nationwide active records, cached restart and invalid-data transitions.

## 0.1.0 — 28 October 2026

- Initial HACS release with the NRW v3 live feed, official home-area polygon matching, YAML secrets, request budgets and warning/count diagnostics.
