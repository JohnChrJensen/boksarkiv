# Boksarkiv — Home Assistant integration

Persistent `sensor.boksarkiv_vaskerom` for the Vaskerom box archive (16 boxes),
sourced from the Obsidian vault via a small HTTP publisher running in an LXC.

## Why a custom integration
MQTT-discovery sensors and template-sensor helpers cannot carry custom attributes,
and REST-pushed entities are transient (they vanish on every HA restart). This
integration creates a real, config-entry-owned entity that survives restarts and
exposes the `bokser` attribute the Lovelace button-cards bind to.

## Architecture
- **Publisher** (LXC `house-data`): a stdlib HTTP server (`publisher/server.py`) that
  parses `Boks-*.md` from the NAS-mounted vault and serves `GET /bokser.json`. Runs as
  a systemd unit (`boksarkiv-publisher.service`) — no cron.
- **Integration** (this repo): polls the publisher every `scan_interval` seconds and
  maintains `sensor.boksarkiv_vaskerom` (state `N/16`, attribute `bokser`).

## Install (HACS)
1. HACS → Custom repositories → add `JohnChrJensen/boksarkiv` (category: Integration).
2. Install "Boksarkiv", restart HA.
3. Settings → Devices & Services → Add Integration → Boksarkiv → enter the publisher
   URL (default `http://192.168.1.29:8765/bokser.json`).

## Publisher
`publisher/server.py` + `publisher/boksarkiv-publisher.service`. Deploy into the LXC
and enable the unit. The publisher reads the vault live, so vault edits appear on the
next poll.