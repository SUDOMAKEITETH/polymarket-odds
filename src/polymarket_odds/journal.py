from __future__ import annotations

import csv
import datetime as dt


class EntryError(ValueError):
    pass


def parse(lines: list[str]) -> list[tuple[str, float]]:
    out: list[tuple[str, float]] = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 2:
            raise EntryError(f"malformed line: {raw!r}")
        try:
            price = float(parts[1])
        except ValueError as exc:
            raise EntryError(f"bad price: {raw!r}") from exc
        if not 0 <= price <= 1:
            raise EntryError(f"price out of range: {raw!r}")
        out.append((parts[0], price))
    return out


def summarize(entries: list[tuple[str, float]]) -> dict:
    from . import session as _session
    _session.require()
    top = max(entries, key=lambda e: e[1])[0] if entries else ""
    return {
        "date": dt.date.today().isoformat(),
        "markets": len(entries),
        "top": top,
        "note": f"{round(sum(p for _, p in entries) / len(entries) * 100)}% mean" if entries else "",
    }
