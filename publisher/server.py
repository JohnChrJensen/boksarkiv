#!/usr/bin/env python3
"""Boksarkiv publisher — serves the Vaskerom box-archive JSON over HTTP.

Parses Boks-*.md (YAML frontmatter + markdown item list) from the NAS-mounted
Obsidian vault and serves the payload the `boksarkiv` Home Assistant integration
polls. Stdlib only; intended to run as a systemd service inside LXC 100 (house-data).

Endpoints:
  GET /            -> info / health
  GET /bokser.json -> {state, friendly_name, icon, bokser[]}
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# Vault dir holding Boks-*.md. Overridable for local testing.
VAULT = Path(os.environ.get(
    "BOKSARKIV_VAULT",
    "/mnt/nas-backup/vault/30-Inventar/Hylle-vaskerom",
))
HOST = os.environ.get("BOKSARKIV_HOST", "0.0.0.0")
PORT = int(os.environ.get("BOKSARKIV_PORT", "8765"))
MAKS_PUNKTER = 3


def les_note(fil: Path):
    """Parse one Boks-*.md -> (frontmatter dict, list of item strings).

    Faithful to the proven publiser_inventar_local.py parser: frontmatter is the
    key:value block between the first two '---' lines; items are lines beginning
    '- ' or '* '. A bare '- ' (empty item) strips to '-', which does not match the
    two-char '- ' prefix, so empty items are dropped naturally.
    """
    fm, punkter = {}, []
    linjer = fil.read_text(encoding="utf-8").splitlines()
    i_frontmatter = False
    ferdig_frontmatter = False
    for nr, linje in enumerate(linjer):
        strippet = linje.strip()
        if nr == 0 and strippet == "---":
            i_frontmatter = True
            continue
        if i_frontmatter and not ferdig_frontmatter:
            if strippet == "---":
                ferdig_frontmatter = True
            elif ":" in linje:
                nokkel, verdi = linje.split(":", 1)
                fm[nokkel.strip()] = verdi.strip().strip('"')
            continue
        if strippet.startswith(("- ", "* ")):
            punkter.append(strippet[2:].strip())
    return fm, punkter


def lag_oppsummering(fm: dict, punkter: list) -> str:
    manuell = fm.get("oppsummering", "")
    if manuell and manuell != "(tom)":
        return manuell
    if not punkter:
        return ""
    tekst = ", ".join(punkter[:MAKS_PUNKTER])
    if len(punkter) > MAKS_PUNKTER:
        tekst += f" (+{len(punkter) - MAKS_PUNKTER} til)"
    return tekst


def build_payload():
    bokser = []
    for fil in sorted(VAULT.glob("Boks-*.md")):
        fm, punkter = les_note(fil)
        if "boks" not in fm:
            continue
        try:
            bokser.append({
                "boks": int(fm["boks"]),
                "hylle": fm.get("hylle", "?"),
                "rad": int(fm.get("rad", 0)),
                "kolonne": int(fm.get("kolonne", 0)),
                "oppsummering": lag_oppsummering(fm, punkter),
                "innhold": punkter,
                "antall": len(punkter),
                "oppdatert": fm.get("oppdatert", ""),
            })
        except ValueError:
            pass  # skip a box with invalid numbers (matches reference behaviour)
    bokser.sort(key=lambda b: b["boks"])
    fylte = sum(1 for b in bokser if b["oppsummering"])
    return {
        "state": f"{fylte}/{len(bokser)}",
        "friendly_name": "Boksarkiv vaskerom",
        "icon": "mdi:archive-search",
        "bokser": bokser,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        if path in ("/", "/health"):
            self._send(200, {"ok": True, "service": "boksarkiv-publisher",
                             "vault": str(VAULT), "vault_exists": VAULT.exists()})
        elif path == "/bokser.json":
            if not VAULT.exists():
                self._send(503, {"error": "vault path missing", "path": str(VAULT)})
            else:
                try:
                    self._send(200, build_payload())
                except Exception as exc:  # noqa: BLE001
                    self._send(500, {"error": str(exc)})
        else:
            self._send(404, {"error": "not found", "path": self.path})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"boksarkiv-publisher listening on {HOST}:{PORT} (vault={VAULT})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()