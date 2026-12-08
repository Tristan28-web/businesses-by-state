#!/usr/bin/env python3
"""Group US businesses by state, sorted, with a count per state.

Usage:
    python group_by_state.py businesses.csv            # pretty table in the terminal
    python group_by_state.py businesses.csv --csv out.csv
    python group_by_state.py businesses.csv --md       # Markdown table

Input: a CSV with columns name, city, state. State may be a 2-letter code
("CA") or a full name ("California"), in any case. No third-party packages.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from dataclasses import dataclass

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
NAME_TO_CODE = {name.lower(): code for code, name in STATES.items()}


@dataclass(frozen=True)
class Business:
    name: str
    city: str
    state: str  # normalized 2-letter code


def normalize_state(raw: str) -> str | None:
    s = " ".join(raw.split()).strip(" .")
    if s.upper() in STATES:
        return s.upper()
    return NAME_TO_CODE.get(s.lower())


def load(path: str) -> tuple[list[Business], list[str]]:
    """Read the CSV. Returns (valid businesses, warnings for skipped rows)."""
    businesses, warnings = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = {(h or "").strip().lower(): h for h in reader.fieldnames or []}
        missing = {"name", "city", "state"} - fields.keys()
        if missing:
            sys.exit(f"Error: CSV is missing column(s): {', '.join(sorted(missing))}")
        for line_no, row in enumerate(reader, start=2):
            name = (row[fields["name"]] or "").strip()
            city = (row[fields["city"]] or "").strip()
            raw_state = (row[fields["state"]] or "").strip()
            if not (name or city or raw_state):
                continue  # blank line
            state = normalize_state(raw_state)
            if not name or not city:
                warnings.append(f"line {line_no}: missing name or city, skipped")
            elif state is None:
                warnings.append(f"line {line_no}: unknown state {raw_state!r}, skipped")
            else:
                businesses.append(Business(name, city, state))
    return businesses, warnings


def group(businesses: list[Business]) -> list[tuple[str, list[Business]]]:
    """States A-Z (by full name); businesses inside each state sorted by name, then city."""
    groups: dict[str, list[Business]] = defaultdict(list)
    for b in businesses:
        groups[b.state].append(b)
    ordered = sorted(groups.items(), key=lambda kv: STATES[kv[0]])
    return [(st, sorted(bs, key=lambda b: (b.name.casefold(), b.city.casefold()))) for st, bs in ordered]


def render_text(groups) -> str:
    rows = [(f"{STATES[st]} ({st})", b.name, b.city) for st, bs in groups for b in bs]
    w_state = max([len("State")] + [len(r[0]) + 6 for r in rows])
    w_name = max([len("Business")] + [len(r[1]) for r in rows])
    w_city = max([len("City")] + [len(r[2]) for r in rows])
    sep = f"+{'-' * (w_state + 2)}+{'-' * (w_name + 2)}+{'-' * (w_city + 2)}+"
    out = [sep, f"| {'State':<{w_state}} | {'Business':<{w_name}} | {'City':<{w_city}} |", sep]
    for st, bs in groups:
        label = f"{STATES[st]} ({st}) — {len(bs)}"
        for i, b in enumerate(bs):
            out.append(f"| {label if i == 0 else '':<{w_state}} | {b.name:<{w_name}} | {b.city:<{w_city}} |")
        out.append(sep)
    total = sum(len(bs) for _, bs in groups)
    n_states = len(groups)
    out.append(f"{total} business{'es' if total != 1 else ''} across {n_states} state{'s' if n_states != 1 else ''}")
    return "\n".join(out)


def render_md(groups) -> str:
    out = ["| State | Count | Business | City |", "|---|---:|---|---|"]
    for st, bs in groups:
        for i, b in enumerate(bs):
            first = i == 0
            out.append(f"| {STATES[st] + f' ({st})' if first else ''} | {len(bs) if first else ''} | {b.name} | {b.city} |")
    out.append("")
    out.append("**Count per state:** " + ", ".join(f"{st} {len(bs)}" for st, bs in groups))
    return "\n".join(out)


def write_csv(groups, path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["state", "state_name", "state_count", "name", "city"])
        for st, bs in groups:
            for b in bs:
                w.writerow([st, STATES[st], len(bs), b.name, b.city])


def main() -> None:
    ap = argparse.ArgumentParser(description="Group US businesses by state with a count per state.")
    ap.add_argument("input", help="CSV file with columns: name, city, state")
    ap.add_argument("--md", action="store_true", help="print a Markdown table instead")
    ap.add_argument("--csv", metavar="OUT", help="also write the grouped result to a CSV file")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    businesses, warnings = load(args.input)
    for w in warnings:
        print(f"Warning: {w}", file=sys.stderr)
    if not businesses:
        sys.exit("No valid rows found.")

    groups = group(businesses)
    print(render_md(groups) if args.md else render_text(groups))
    if args.csv:
        write_csv(groups, args.csv)
        print(f"\nWrote {args.csv}", file=sys.stderr)


if __name__ == "__main__":
    main()
