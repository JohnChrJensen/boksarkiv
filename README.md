# Boksarkiv

Persistent Home Assistant custom integration that keeps
`sensor.boksarkiv_vaskerom` alive across restarts, with the custom `bokser`
attribute the 16 Lovelace `button-card`s read.

- The box list is stored in the config entry options (persisted by HA).
- Push data via the `boksarkiv.update_boks` service: `{"bokser": [...]}`.
- State is `"{filled}/{total}"` where filled = boxes with a non-empty
  `oppsummering`.

Install via HACS (custom repository) or place the `boksarkiv/` folder under
`custom_components/`.