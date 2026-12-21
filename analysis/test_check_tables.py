"""Break temporary copies of the published files and confirm check_tables.py notices.

    python analysis/test_check_tables.py

The originals are only read. Standard library only.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

import check_tables

ROOT = pathlib.Path(__file__).resolve().parent.parent
NQ = "v32/hunter3bp/hunter3bp-nq-4min-trades.csv"
MNQ = "v32/hunter3bp/hunter3bp-mnq-4min-trades.csv"
YM = "v32/hunterict/hunterict-ym-45min-trades.csv"
NQ_ROW = f"| Hunter3BP | NQ 12-26 | 4 min | 14 | $8,715 | 2.42 | ($2,865) | [trades]({NQ}) |\n"


class CheckTables(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        shutil.copy(ROOT / "README.md", self.root)
        for release in ("v31", "v32"):
            shutil.copytree(ROOT / release, self.root / release)

    def edit(self, file, old, new):
        """Replace text that must appear exactly once."""
        path = self.root / file
        text = path.read_bytes().decode("utf-8")
        if file == "README.md":
            text = text.replace("\r\n", "\n")
        self.assertEqual(text.count(old), 1, f"{old!r} in {file}")
        path.write_bytes(text.replace(old, new).encode("utf-8"))

    def edit_trade(self, file, number, column, value):
        path = self.root / file
        lines = path.read_bytes().decode("utf-8").split("\r\n")
        cells = lines[number].split(",")
        cells[check_tables.CSV_HEADER.index(column)] = value
        lines[number] = ",".join(cells)
        path.write_bytes("\r\n".join(lines).encode("utf-8"))

    def assert_fails(self, *expected):
        """Some reported line must contain every expected piece of text."""
        problems, _ = check_tables.check(self.root)
        self.assertTrue(any(all(e in p for e in expected) for p in problems), problems or "nothing reported")

    def test_published_files_match(self):
        self.assertEqual(check_tables.check(self.root), ([], [
            "v32: 32 rows, 2,711 trades match.", "v31: 30 rows, 2,702 trades match."]))

    def test_exit_codes(self):
        command = [sys.executable, str(ROOT / "analysis" / "check_tables.py"), "--root", str(self.root)]
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
        self.edit("README.md", "| 14 | $8,715 |", "| 14 | $8,716 |")
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertRegex(run.stdout, r"README\.md: row \d+: Net: expected \$8,715, found \$8,716")

    # Wrong figures in the README

    def test_net_one_cent_out(self):
        self.edit("README.md", "| 14 | $8,715 |", "| 14 | $8,715.01 |")
        self.assert_fails("README.md", "Net", "expected $8,715,", "found $8,715.01")

    def test_net_wrong_sign(self):
        self.edit("README.md", "| 251 | -$383 |", "| 251 | $383 |")
        self.assert_fails("README.md", "Net", "expected -$383", "found $383")

    def test_trade_count(self):
        self.edit("README.md", "| 14 | $8,715 |", "| 15 | $8,715 |")
        self.assert_fails("README.md", "Trades", "expected 14", "found 15")

    def test_profit_factor(self):
        self.edit("README.md", "| $8,715 | 2.42 |", "| $8,715 | 2.43 |")
        self.assert_fails("README.md", "Profit factor", "expected 2.42", "found 2.43")

    def test_drawdown(self):
        self.edit("README.md", "| 2.42 | ($2,865) |", "| 2.42 | ($2,860) |")
        self.assert_fails("README.md", "Max drawdown", "expected ($2,865)", "found ($2,860)")

    def test_no_losses_label_on_a_log_with_losses(self):
        self.edit("README.md", "| $8,715 | 2.42 |", "| $8,715 | no losses |")
        self.assert_fails("README.md", "Profit factor", "expected 2.42", "found no losses")

    def test_number_on_a_log_without_losses(self):
        self.edit("README.md", "| 1 | $315 | no losses |", "| 1 | $315 | 9.99 |")
        self.assert_fails("README.md", "Profit factor", "expected no losses", "found 9.99")

    def test_v32_totals(self):
        for old, new, field in (
            ("made $241,330 together", "made $241,331 together", "full-size total"),
            ("micro templates $18,957.25,", "micro templates $18,957.24,", "micro total"),
            ("across 2,711 trades in", "across 2,712 trades in", "V3.2 trades"),
        ):
            with self.subTest(field):
                self.edit("README.md", old, new)
                self.assert_fails("README.md", field)
                self.edit("README.md", new, old)

    def test_v32_totals_sentence_missing(self):
        self.edit("README.md", "made $241,330 together", "made money together")
        self.assert_fails("README.md", "V3.2 totals")

    # Wrong rows and links

    def test_row_removed(self):
        self.edit("README.md", NQ_ROW, "")
        self.assert_fails(NQ, "one README row linking it")

    def test_row_duplicated(self):
        self.edit("README.md", NQ_ROW, NQ_ROW * 2)
        self.assert_fails("README.md", "File", "no other row links", NQ)

    def test_links_swapped(self):
        self.edit("README.md", f"({NQ})", "(SWAP)")
        self.edit("README.md", f"({MNQ})", f"({NQ})")
        self.edit("README.md", "(SWAP)", f"({MNQ})")
        self.assert_fails("README.md", "Instrument", "expected MNQ", "found NQ")

    def test_bad_link(self):
        for bad in ("/" + NQ, "C:/" + NQ, "v32/../" + NQ, "https://example.com/" + NQ, NQ.replace("v32", "v31"),
                    NQ.replace("/", "\\"), NQ.replace("nq", "NQ")):
            with self.subTest(bad):
                self.edit("README.md", f"({NQ})", f"({bad})")
                self.assert_fails("README.md", "File", bad)
                shutil.copy(ROOT / "README.md", self.root)

    def test_row_missing_a_cell(self):
        self.edit("README.md", "| 14 | $8,715 | 2.42 |", "| 14 | $8,715 |")
        self.assert_fails("README.md", "columns", "expected 8", "found 7")

    def test_row_cut_off_from_the_table(self):
        self.edit("README.md", NQ_ROW, NQ_ROW + "\n")
        self.assert_fails("README.md", "one unbroken table")

    def test_wrong_bars_and_strategy(self):
        self.edit("README.md", NQ_ROW, NQ_ROW.replace("4 min |", "5 min |", 1).replace("Hunter3BP", "HunterGC"))
        self.assert_fails("README.md", "Bars", "expected 4 min", "found 5 min")
        self.assert_fails("README.md", "Strategy", "expected Hunter3BP", "found HunterGC")

    def test_file_named_for_another_contract(self):
        self.edit("README.md", "| HunterICT | YM 12-26 | 45 min | 1 |", "| HunterICT | ES 12-26 | 45 min | 1 |")
        self.edit_trade(YM, 1, "Instrument", "ES 12-26")
        self.assert_fails("README.md", "Instrument", "expected YM,", "found ES")

    def test_header_changed(self):
        path = self.root / "README.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("| Trades | Net |", "| Net | Trades |"), encoding="utf-8")
        self.assert_fails("README.md", "table header")

    def test_heading_missing(self):
        self.edit("README.md", "\n## V3.1 templates", "\n## Older templates")
        self.assert_fails("README.md", "heading", "V3.1 templates")

    # Wrong trade logs

    def test_profit_changed(self):
        self.edit_trade(YM, 1, "Profit", "$315.01")
        self.assert_fails(YM, "row 2", "Cum. net profit", "expected $315.01", "found $315")

    def test_middle_running_total_changed(self):
        self.edit_trade(NQ, 5, "Cum. net profit", "$1.00")
        self.assert_fails(NQ, "row 6", "Cum. net profit", "found $1")

    def test_malformed_amounts(self):
        for bad in ("", "315.00", "$315.0", "$3,15.00", "-($315.00)", "$nan", "($315.00"):
            with self.subTest(bad):
                self.edit_trade(YM, 1, "Profit", f'"{bad}"')
                self.assert_fails(YM, "row 2", "dollar amounts")
                shutil.copy(ROOT / YM, self.root / YM)

    def test_trade_numbers_out_of_order(self):
        self.edit_trade(NQ, 3, "Trade number", "4")
        self.assert_fails(NQ, "row 4", "Trade number", "expected 3", "found 4")

    def test_trade_from_another_instrument_or_strategy(self):
        for column, value in (("Instrument", "ES 12-26"), ("Strategy", "HunterGC")):
            with self.subTest(column):
                self.edit_trade(NQ, 3, column, value)
                self.assert_fails(NQ, "one pair in the whole file", value)
                shutil.copy(ROOT / NQ, self.root / NQ)

    def test_whole_log_from_another_strategy(self):
        self.edit_trade(YM, 1, "Strategy", "HunterGC")
        self.assert_fails(YM, "Strategy", "expected HunterICT_NT", "found HunterGC")

    def test_unusable_logs(self):
        header = (self.root / YM).read_bytes().split(b"\r\n")[0]
        for data, field in ((b"", "header"), (header + b"\r\n", "data"), (header + b"\r\n1,YM\r\n", "columns"),
                            (header + b"\r\n\r\n", "columns"), (b"\xff", "file")):
            with self.subTest(data[-10:]):
                (self.root / YM).write_bytes(data)
                self.assert_fails(YM, field)

    def test_log_missing(self):
        (self.root / YM).unlink()
        self.assert_fails(YM, "a readable CSV")

    def test_extra_file(self):
        shutil.copy(self.root / YM, self.root / "v32" / "copy.csv")
        self.assert_fails("v32/copy.csv", "one README row linking it")

    def test_untracked_file(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)
        git("init")
        git("add", "v31", "v32")
        self.assertEqual(check_tables.check(self.root)[0], [])
        git("rm", "--cached", YM)
        self.assert_fails(YM, "both on disk and tracked by git")

    # Money formats and arithmetic

    def test_money(self):
        for text, value in (("$1,210.00", 121000), ("-$390.00", -39000), ("($305.50)", -30550), ("$2325.00", 232500), ("$0", 0)):
            self.assertEqual(check_tables.cents(text), value)

    def test_drawdown_counts_from_zero(self):
        self.assertEqual(check_tables.drawdown([-500, 200]), -500)
        self.assertEqual(check_tables.drawdown([500, -200, -400, 900]), -600)

    def test_profit_factor_rounds_half_up(self):
        self.assertEqual(check_tables.profit_factor([201, -200]), "1.01")  # exactly 1.005


if __name__ == "__main__":
    unittest.main()
