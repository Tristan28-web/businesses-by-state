# Businesses by State

Takes a list of US businesses (name, city, state) and outputs a sorted table grouped by state, with a count per state.

**Live demo:** https://tristan28-web.github.io/businesses-by-state/

There are two versions of the same logic:

| File | What it is |
|---|---|
| `index.html` | Browser tool. Paste rows, see the grouped table, per-state count bars, and copy the result as CSV or Markdown. No install. |
| `group_by_state.py` | Command-line version (Python 3.9+, standard library only). |
| `businesses.csv` | The 10 sample businesses. |

## Run it

```
python group_by_state.py businesses.csv          # table in the terminal
python group_by_state.py businesses.csv --md     # Markdown table
python group_by_state.py businesses.csv --csv grouped.csv
```

Or open `index.html` in any browser.

## Sample output

```
+-----------------------+---------------------+---------------+
| State                 | Business            | City          |
+-----------------------+---------------------+---------------+
| California (CA) — 3   | Blue Bottle Coffee  | Oakland       |
|                       | In-N-Out Burger     | Irvine        |
|                       | Tartine Bakery      | San Francisco |
+-----------------------+---------------------+---------------+
| Florida (FL) — 1      | Joe's Stone Crab    | Miami Beach   |
+-----------------------+---------------------+---------------+
| Michigan (MI) — 1     | Zingerman's Deli    | Ann Arbor     |
+-----------------------+---------------------+---------------+
| New York (NY) — 1     | Shake Shack         | New York      |
+-----------------------+---------------------+---------------+
| Oregon (OR) — 1       | Voodoo Doughnut     | Portland      |
+-----------------------+---------------------+---------------+
| Texas (TX) — 2        | Hopdoddy Burger Bar | Austin        |
|                       | Whataburger         | San Antonio   |
+-----------------------+---------------------+---------------+
| Vermont (VT) — 1      | Ben & Jerry's       | Burlington    |
+-----------------------+---------------------+---------------+
10 businesses across 7 states
```

## Rules

- States are sorted A to Z by full name (the web version can also sort by count). Businesses within a state are sorted by name, then city.
- State can be a code (`TX`) or a full name (`Texas`), in any case and with extra spaces. DC is accepted.
- Rows with a missing name or city, or a state that isn't a US state, are skipped with a warning that gives the line number, so bad data never disappears silently.
- The web version accepts comma- or tab-separated rows (pasted straight from a spreadsheet) and quoted names that contain commas.

## How I used AI

I built this with Claude (in Claude Code), giving it the task spec and asking it to plan the edge cases before writing any code. It drafted the Python script and the browser version from one shared set of rules, so both sort, normalize states and handle bad rows the same way. I then had it test both on the sample data and on deliberately broken input (unknown state, missing city, a name with a comma, tab-separated rows, "california" in lowercase). I reviewed each output and had it fix what I caught, like "1 businesses" pluralization and a stats row that wrapped badly on a phone. The whole thing took well under the 2-hour limit, and most of my time went into reviewing and testing rather than typing code.
