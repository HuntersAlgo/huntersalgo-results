"""Check the published files against the numbers in README.md.

    python scripts/check_results.py

For every row of the V3.2 and V3.1 tables it opens the linked trade log and
checks the instrument, the trade count and the net result, and that the last
running total equals the sum of the Profit column. It also checks the V3.2
totals, the HunterML and HunterBreakOut trade counts, the HunterML excursion
arithmetic, and the folder and file counts. It reads the files only; it never
changes them. Standard library only. Exits 1 if anything does not match.
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIRS = ("hunterml", "v31", "v32", "hunterbreakout")

V3_ROW = re.compile(
    r"^\| (Hunter\w+) \| ([A-Z]+ \d\d-\d\d) \| (\d+) min \| ([\d,]+) \| (-?\$[\d,.]+) \|"
    r"[^|\n]*\|[^|\n]*\| \[trades\]\(([^)\s]+)\) \|[ \t]*$",
    re.M,
)
ML_ROW = re.compile(
    r"^\| (\d\d) \|[^|\n]*\|[^|\n]*\| ([\d,]+) \|[^|\n]*\|[^|\n]*\| "
    r"\[trades\]\(([^)\s]+)\) · \[excursions\]\(([^)\s]+)\) \|[ \t]*$",
    re.M,
)
FOLDER_ROW = re.compile(r"^\| \[`[\w/]+`\]\(([\w/]+)\) \| (\d+) (CSV|JSON) \|", re.M)

problems = []


def money(text):
    """'$1,210.00', '-$390.00' or '($305.00)' as a number."""
    s = text.strip().replace("$", "").replace(",", "")
    if s.startswith("(") and s.endswith(")"):
        return -float(s[1:-1])
    return float(s)


def usd(value):
    """Format the way the README does: $241,330, $18,957.25, -$383."""
    s = f"${abs(value):,.2f}"
    if s.endswith(".00"):
        s = s[:-3]
    return ("-" if value < 0 else "") + s


def count(text):
    return int(text.replace(",", ""))


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def section(readme, heading):
    """Body of the '## <heading>...' section, up to the next '## ' heading."""
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    if not m:
        problems.append(f"README: no section starting '## {heading}'")
        return ""
    return m.group(1)


def is_micro(instrument):
    symbol = instrument.split()[0]
    return len(symbol) == 3 and symbol.startswith("M")


def check_v3(readme, heading, folder):
    rows = V3_ROW.findall(section(readme, heading))
    if not rows:
        problems.append(f"{heading}: no table rows found")
    linked = set()
    for strategy, instrument, bars, trades, net, link in rows:
        label = f"{folder} {strategy} {instrument} {bars} min"
        linked.add(link)
        path = ROOT / link
        if not link.startswith(folder + "/"):
            problems.append(f"{label}: link {link} is outside {folder}/")
        if f"-{bars}min-" not in link:
            problems.append(f"{label}: file name {link} does not say {bars}min")
        if not path.is_file():
            problems.append(f"{label}: {link} does not exist")
            continue
        log = read_csv(path)
        if len(log) != count(trades):
            problems.append(f"{label}: README says {trades} trades, {link} has {len(log)}")
        total = sum(money(r["Profit"]) for r in log)
        if abs(total - money(net)) > 0.005:
            problems.append(f"{label}: README says {net} net, {link} sums to {usd(total)}")
        if log and abs(money(log[-1]["Cum. net profit"]) - total) > 0.005:
            problems.append(f"{label}: last 'Cum. net profit' in {link} is not the sum of 'Profit'")
        other = sorted({r["Instrument"] for r in log} - {instrument})
        if other:
            problems.append(f"{label}: {link} also holds {', '.join(other)}")
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*.csv")}
    for path in sorted(on_disk - linked):
        problems.append(f"{heading}: {path} is not in the README table")
    return rows


def check_v32_totals(readme, rows):
    body = section(readme, "V3.2 templates")
    full = sum(money(r[4]) for r in rows if not is_micro(r[1]))
    micro = sum(money(r[4]) for r in rows if is_micro(r[1]))
    trades = sum(count(r[3]) for r in rows)
    for claim in (usd(full), usd(micro), f"{trades:,} trades", f"all {len(rows)} logs"):
        if claim not in body:
            problems.append(f"V3.2: README should state '{claim}' (computed from the table)")
    return trades


def check_hunterml(readme):
    body = section(readme, "HunterML templates")
    rows = ML_ROW.findall(body)
    if len(rows) != 10:
        problems.append(f"HunterML: expected 10 table rows, found {len(rows)}")
    total = 0
    for num, trades, trade_link, excursion_link in rows:
        for link in (trade_link, excursion_link):
            path = ROOT / link
            if not path.is_file():
                problems.append(f"HunterML {num}: {link} does not exist")
                continue
            log = read_csv(path)
            if len(log) != count(trades):
                problems.append(f"HunterML {num}: README says {trades} trades, {link} has {len(log)}")
            if link == excursion_link:
                off = sum(
                    abs((float(r["exit_price"]) - float(r["entry_price"])) * 20
                        * (1 if r["entry_signal"] == "MLLong" else -1)
                        - float(r["pnl_currency"])) > 0.01
                    for r in log
                )
                if off:
                    problems.append(f"HunterML {num}: {off} rows in {link} do not equal the price move x $20")
        total += count(trades)
    if f"{total:,} logged trades" not in body:
        problems.append(f"HunterML: README should state '{total:,} logged trades'")
    return total


def check_breakout(readme):
    m = re.search(r"An array of ([\d,]+) trades", readme)
    path = ROOT / "hunterbreakout" / "hunterbreakout-trades.json"
    trades = json.loads(path.read_text(encoding="utf-8-sig"))
    if not m or count(m.group(1)) != len(trades):
        problems.append(f"HunterBreakOut: README trade count does not match {len(trades)} in the JSON file")
    return len(trades)


def check_counts(readme):
    for folder, number, kind in FOLDER_ROW.findall(readme):
        found = len(list((ROOT / folder).rglob(f"*.{kind.lower()}")))
        if found != int(number):
            problems.append(f"README says {folder}/ holds {number} {kind}, found {found}")
    files = [p for d in DATA_DIRS for p in (ROOT / d).rglob("*") if p.suffix in (".csv", ".json")]
    m = re.search(r"All (\d+) files", readme)
    if not m or int(m.group(1)) != len(files):
        problems.append(f"README file total does not match {len(files)} data files")
    return len(files)


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    v32 = check_v3(readme, "V3.2 templates", "v32")
    v32_trades = check_v32_totals(readme, v32)
    v31 = check_v3(readme, "V3.1 templates", "v31")
    ml = check_hunterml(readme)
    breakout = check_breakout(readme)
    files = check_counts(readme)
    if problems:
        print("\n".join(problems))
        print(f"{len(problems)} mismatch(es) between README.md and the files.")
        return 1
    print(f"V3.2: {len(v32)} logs, {v32_trades:,} trades, counts and nets match.")
    print(f"V3.1: {len(v31)} logs, {sum(count(r[3]) for r in v31):,} trades, counts and nets match.")
    print(f"HunterML: {ml:,} trades across 10 templates, excursions consistent.")
    print(f"HunterBreakOut: {breakout} trades. {files} data files in total.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
