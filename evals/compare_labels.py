import json
from pathlib import Path

MINE_PATH = "data/ticket_drafts.jsonl"
THEIRS_PATH = "data/labels_claude.jsonl"
FIELDS = ["case_type", "category", "priority", "runbook_id"]
MISSING = "<missing>"
RUNBOOK_IDS = {p.stem for p in Path("data/runbooks").glob("*.md")}


def load(path: str) -> dict[str, dict]:
    rows = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return {r["id"]: r for r in rows}


def show(value) -> str:
    """Format a label for printing; JSON null would otherwise print as Python's 'None'."""
    return "null" if value is None else str(value)


def report_bad_runbook_ids(name: str, rows: dict[str, dict]) -> int:
    """Print every runbook_id that is neither JSON null nor the name of a file in data/runbooks/.

    Catches typos and quoted nulls ("null" as text), which would otherwise show up as
    false disagreements. Returns the number of bad rows.
    """
    bad = 0
    for i, row in rows.items():
        value = row.get("runbook_id", None)
        if "runbook_id" in row and value is not None and value not in RUNBOOK_IDS:
            bad += 1
            hint = " (text, not JSON null: remove the quotes)" if str(value).lower() in ("null", "none") else ""
            print(f"  {name} {i}: unknown runbook_id {value!r}{hint}")
    return bad


def report_problems(name: str, rows: dict[str, dict], fields: list[str]) -> int:
    """Print every row that lacks a compared field, and any unexpected keys it has instead.

    Returns the number of problem rows, so the caller can say whether results are complete.
    """
    problems = 0
    for i, row in rows.items():
        missing = [f for f in fields if f not in row]
        if missing:
            problems += 1
            extra = [k for k in row if k not in fields and k not in ("id", "text", "split", "reason")]
            hint = f" (unexpected keys: {', '.join(extra)})" if extra else ""
            print(f"  {name} {i}: missing {', '.join(missing)}{hint}")
    return problems


mine = load(MINE_PATH)
theirs = load(THEIRS_PATH)

# Check the data before comparing, so a typo in one row is reported instead of crashing the run.
print("Data checks:")
problem_count = report_problems(MINE_PATH, mine, FIELDS) + report_problems(THEIRS_PATH, theirs, FIELDS)
problem_count += report_bad_runbook_ids(MINE_PATH, mine) + report_bad_runbook_ids(THEIRS_PATH, theirs)
only_mine = sorted(set(mine) - set(theirs))
only_theirs = sorted(set(theirs) - set(mine))
if only_mine:
    print(f"  ids only in {MINE_PATH}: {', '.join(only_mine)}")
if only_theirs:
    print(f"  ids only in {THEIRS_PATH}: {', '.join(only_theirs)}")
if not (problem_count or only_mine or only_theirs):
    print("  OK")

shared_ids = [i for i in mine if i in theirs]

print("\nAgreement (rows missing the field in either file are skipped for that field):")
for field in FIELDS:
    comparable = [i for i in shared_ids if field in mine[i] and field in theirs[i]]
    agreed = sum(mine[i][field] == theirs[i][field] for i in comparable)
    skipped = len(shared_ids) - len(comparable)
    pct = f"{agreed / len(comparable):.0%}" if comparable else "n/a"
    note = f", {skipped} skipped" if skipped else ""
    print(f"{field}: {agreed}/{len(comparable)} agree ({pct}){note}")

print("\nDisagreements:")
for i in shared_ids:
    diffs = []
    for f in FIELDS:
        m, t = mine[i].get(f, MISSING), theirs[i].get(f, MISSING)
        if MISSING not in (m, t) and m != t:
            diffs.append(f"{f}: mine={show(m)} theirs={show(t)}")
    if diffs:
        print(f"{i}: {'; '.join(diffs)}")
        print(f"   their reason: {theirs[i].get('reason', MISSING)}")
