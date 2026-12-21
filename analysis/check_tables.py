"""Recompute every V3.2 and V3.1 table row in README.md from its trade log.

    python analysis/check_tables.py
    python analysis/check_tables.py --root path/to/copy

scripts/check_results.py checks trade counts, nets and totals across the whole
repo. This one covers only the V3.2 and V3.1 tables, and also recomputes the
profit factor, the closed-trade drawdown and the running total after each trade.
It shares no code with that script. Offline, read only, standard library only.
Exits 1 if anything does not match.

Every trade log must be linked by exactly one row, and be named

    <release>/<strategy>/<strategy>-<contract>-<bars>min-trades.csv

where <strategy> is a key of STRATEGIES below, <contract> is the first word of
the Instrument column in lower case, and <bars> is the Bars column.

Profit factor is gross profit divided by gross loss, to two decimals. A log with
no losing trades must say "no losses". Max drawdown is the largest fall in the
running total from its highest point so far, starting from zero.
"""
import argparse
import csv
import pathlib
import re
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal

# Folder and file name: (name in README.md, Strategy column in the trade log)
STRATEGIES = {
    "hunter3bp": ("Hunter3BP", "Hunter3BP_NT"),
    "hunterbreakout": ("HunterBreakOut", "HunterBreakOut_NT"),
    "hunterema": ("HunterEMA", "HunterEMA_NT"),
    "hunterflare": ("HunterFlare", "HunterFlare_NT"),
    "huntergc": ("HunterGC", "HunterGC"),
    "hunterict": ("HunterICT", "HunterICT_NT"),
    "hunterkillshot": ("HunterKillShot", "Hunter_KillShot_NT"),
}
MICROS = {"MES", "MGC", "MNQ", "MYM"}
RELEASES = {"v32": "## V3.2 templates", "v31": "## V3.1 templates"}

TABLE_HEADER = ["Strategy", "Instrument", "Bars", "Trades", "Net", "Profit factor", "Max drawdown", "File"]
CSV_HEADER = [
    "Trade number", "Instrument", "Account", "Strategy", "Market pos.", "Qty", "Entry price", "Exit price",
    "Entry time", "Exit time", "Entry name", "Exit name", "Profit", "Cum. net profit", "Commission",
    "Clearing Fee", "Exchange Fee", "IP Fee", "NFA Fee", "MAE", "MFE", "ETD", "Bars", "",
]

AMOUNT = r"\$(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d\d)?"
MONEY = re.compile(rf"-?{AMOUNT}|\({AMOUNT}\)")
LINK = re.compile(r"\[trades\]\(([^()\s]+)\)")
LOG_PATH = re.compile(r"(v3[12])/([a-z0-9]+)/([a-z0-9]+)-([a-z0-9]+)-([1-9]\d*)min-trades\.csv")
V32_TOTALS = re.compile(
    rf"The sixteen full-size templates made ({AMOUNT}) together and the sixteen micro templates "
    rf"({AMOUNT}), across ([\d,]+) trades in all 32 logs\."
)


def cents(text):
    """'$1,210.00', '-$390.00' or '($305.00)' as whole cents. ValueError if malformed."""
    if not MONEY.fullmatch(text):
        raise ValueError(f"not a dollar amount: {text!r}")
    value = int(Decimal(re.sub(r"[-$,()]", "", text)) * 100)
    return -value if text[0] in "-(" else value


def usd(value):
    """Whole cents the way the README writes a net: $241,330, $18,957.25, -$383."""
    text = f"${abs(value) // 100:,}"
    if value % 100:
        text += f".{abs(value) % 100:02d}"
    return ("-" if value < 0 else "") + text


class Report:
    def __init__(self):
        self.lines = []

    def fail(self, file, row, field, expected, actual):
        self.lines.append(f"{file}: row {row}: {field}: expected {expected}, found {actual}")

    def compare(self, file, row, field, expected, actual):
        if expected != actual:
            self.fail(file, row, field, expected, actual)


def read_log(root, link, report):
    """The strategy, instrument and profits in one trade log, or None if it cannot be used."""
    before = len(report.lines)
    try:
        with open(root / link, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f, strict=True))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        report.fail(link, "-", "file", "a readable CSV", error)
        return None
    if not rows or rows[0] != CSV_HEADER:
        report.fail(link, 1, "header", CSV_HEADER, rows[0] if rows else "an empty file")
        return None
    if len(rows) == 1:
        report.fail(link, 2, "data", "at least one trade", "none")
        return None

    profits, running, names = [], 0, set()
    for line, row in enumerate(rows[1:], 2):
        if len(row) != len(CSV_HEADER) or row[-1] != "":
            report.fail(link, line, "columns", f"{len(CSV_HEADER)} with the last one empty", row)
            return None
        trade = dict(zip(CSV_HEADER, row))
        report.compare(link, line, "Trade number", str(line - 1), trade["Trade number"])
        names.add((trade["Strategy"], trade["Instrument"]))
        try:
            profit, stated = cents(trade["Profit"]), cents(trade["Cum. net profit"])
        except ValueError as error:
            report.fail(link, line, "Profit / Cum. net profit", "dollar amounts", error)
            return None
        running += profit
        report.compare(link, line, "Cum. net profit", usd(running), usd(stated))
        profits.append(profit)
    if len(names) != 1:
        report.fail(link, "-", "Strategy and Instrument", "one pair in the whole file", sorted(names))
    return None if len(report.lines) > before else (*names.pop(), profits)


def profit_factor(profits):
    losses = -sum(p for p in profits if p < 0)
    if losses == 0:
        return "no losses"
    wins = sum(p for p in profits if p > 0)
    return str((Decimal(wins) / losses).quantize(Decimal("0.01"), ROUND_HALF_UP))


def drawdown(profits):
    """Largest fall from the running peak, as zero or a negative number of cents."""
    running = peak = worst = 0
    for profit in profits:
        running += profit
        peak = max(peak, running)
        worst = min(worst, running - peak)
    return worst


def table(lines, heading, report):
    """(line number, cells) for each row of the one table under a heading."""
    starts = [i for i, line in enumerate(lines) if line.startswith(heading)]
    if len(starts) != 1:
        report.fail("README.md", "-", "heading", f"one '{heading}'", len(starts))
        return []
    start = starts[0] + 1
    end = next((i for i in range(start, len(lines)) if re.match(r"#{1,3} ", lines[i])), len(lines))
    rows = [(i + 1, [c.strip() for c in lines[i].strip().strip("|").split("|")])
            for i in range(start, end) if lines[i].lstrip().startswith("|")]
    if not rows:
        report.fail("README.md", start, "table", f"a table under '{heading}'", "none")
        return []
    report.compare("README.md", rows[0][0], "table header", TABLE_HEADER, rows[0][1])
    if len(rows) < 3 or any(not re.fullmatch(r":?-+:?", c) for c in rows[1][1]):
        report.fail("README.md", rows[0][0], "table", "a header, a separator and at least one row", f"{len(rows)} lines")
        return []
    if rows[-1][0] - rows[0][0] != len(rows) - 1:
        report.fail("README.md", rows[0][0], "table", "one unbroken table", "a gap between its rows")
    return rows[2:]


def check_row(root, release, line, cells, linked, report):
    """Check one README row. Returns (is micro, net, trades) from the log, or None."""
    if len(cells) != len(TABLE_HEADER):
        report.fail("README.md", line, "columns", len(TABLE_HEADER), len(cells))
        return None
    strategy, instrument, bars, trades, net, factor, worst, file = cells
    link = LINK.fullmatch(file)
    path = LOG_PATH.fullmatch(link[1]) if link else None
    if not path or path[1] != release or path[2] != path[3] or path[2] not in STRATEGIES:
        report.fail("README.md", line, "File", f"[trades]({release}/<strategy>/<strategy>-<contract>-<bars>min-trades.csv)", file)
        return None
    link = link[1]
    if link in linked:
        report.fail("README.md", line, "File", "a log no other row links", f"{link}, also on line {linked[link]}")
        return None
    linked[link] = line

    shown, logged = STRATEGIES[path[2]]
    contract = path[4].upper()
    report.compare("README.md", line, "Strategy", shown, strategy)
    report.compare("README.md", line, "Instrument", contract, instrument.split(" ")[0])
    report.compare("README.md", line, "Bars", f"{path[5]} min", bars)

    log = read_log(root, link, report)
    if log is None:
        return None
    log_strategy, log_instrument, profits = log
    report.compare(link, "-", "Strategy", logged, log_strategy)
    report.compare("README.md", line, "Instrument", log_instrument, instrument)
    report.compare("README.md", line, "Trades", f"{len(profits):,}", trades)
    report.compare("README.md", line, "Net", usd(sum(profits)), net)
    report.compare("README.md", line, "Profit factor", profit_factor(profits), factor)
    fall = drawdown(profits)
    report.compare("README.md", line, "Max drawdown", f"({usd(-fall)})" if fall else "$0", worst)
    return contract in MICROS, sum(profits), len(profits)


def check_v32_totals(readme, results, report):
    claims = list(V32_TOTALS.finditer(readme))
    if len(claims) != 1:
        report.fail("README.md", "-", "V3.2 totals", "one sentence stating the totals", len(claims))
        return
    line = readme.count("\n", 0, claims[0].start()) + 1
    full = [net for micro, net, _ in results if not micro]
    micros = [net for micro, net, _ in results if micro]
    report.compare("README.md", line, "V3.2 full-size and micro logs", (16, 16), (len(full), len(micros)))
    report.compare("README.md", line, "V3.2 full-size total", usd(sum(full)), claims[0][1])
    report.compare("README.md", line, "V3.2 micro total", usd(sum(micros)), claims[0][2])
    report.compare("README.md", line, "V3.2 trades", f"{sum(n for *_, n in results):,}", claims[0][3])


def check(root):
    report, summary = Report(), []
    try:
        readme = (root / "README.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        report.fail("README.md", "-", "file", "a readable README.md", error)
        return report.lines, summary

    linked = {}
    for release, heading in RELEASES.items():
        rows = table(readme.splitlines(), heading, report)
        results = [check_row(root, release, line, cells, linked, report) for line, cells in rows]
        results = [r for r in results if r]
        if release == "v32" and len(results) == len(rows):
            check_v32_totals(readme, results, report)
        summary.append(f"{release}: {len(results)} rows, {sum(n for *_, n in results):,} trades match.")

    on_disk = {p.relative_to(root).as_posix() for r in RELEASES for p in (root / r).rglob("*") if p.is_file()}
    for path in sorted(on_disk - linked.keys()):
        report.fail(path, "-", "file", "one README row linking it", "none")
    if (root / ".git").exists():
        tracked = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *RELEASES],
                                 capture_output=True, text=True, encoding="utf-8", check=True).stdout
        for path in sorted(on_disk ^ set(filter(None, tracked.split("\0")))):
            report.fail(path, "-", "file", "both on disk and tracked by git", "only one of them")
    return report.lines, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent)
    problems, summary = check(parser.parse_args().root)
    if problems:
        print("\n".join(problems))
        print(f"{len(problems)} mismatch(es).")
        return 1
    print("\n".join(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
