import os
import unittest
import zipfile
import xml.etree.ElementTree as ET

from tests.support import load, run, workdir, write

SKILL, SCRIPT = "md-to-xlsx", "md_to_xlsx.py"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
BUILTIN_FMTS = {9: "0%", 10: "0.00%", 3: "#,##0", 4: "#,##0.00"}


class Book(object):
    """Sheets of a written .xlsx as {sheet name: {cell ref: value}} plus each cell's number format."""

    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            self.parts = {n: z.read(n).decode("utf-8") for n in z.namelist()}
        wb = ET.fromstring(self.parts["xl/workbook.xml"])
        self.names = [s.get("name") for s in wb.find(S + "sheets")]
        sst = ET.fromstring(self.parts["xl/sharedStrings.xml"])
        self.sst_unique = int(sst.get("uniqueCount"))
        strings = ["".join(t.text or "" for t in si.iter(S + "t")) for si in sst]
        styles = ET.fromstring(self.parts["xl/styles.xml"])
        custom = {int(f.get("numFmtId")): f.get("formatCode") for f in styles.iter(S + "numFmt")}
        xf_fmt = []
        for xf in styles.find(S + "cellXfs"):
            fid = int(xf.get("numFmtId"))
            xf_fmt.append(custom.get(fid) or BUILTIN_FMTS.get(fid))
        self.cells, self.fmts, self.xml = {}, {}, {}
        for i, name in enumerate(self.names, 1):
            xml = self.parts["xl/worksheets/sheet%d.xml" % i]
            self.xml[name] = xml
            cells, fmts = {}, {}
            for c in ET.fromstring(xml).iter(S + "c"):
                ref, t, v, f = c.get("r"), c.get("t"), c.find(S + "v"), c.find(S + "f")
                if f is not None:
                    cells[ref] = ("formula", f.text)
                elif t == "s":
                    cells[ref] = strings[int(v.text)]
                elif t == "b":
                    cells[ref] = v.text == "1"
                else:
                    cells[ref] = float(v.text)
                fmts[ref] = xf_fmt[int(c.get("s", "0"))]
            self.cells[name], self.fmts[name] = cells, fmts


def convert(name, text, *args):
    with workdir() as d:
        src = write(os.path.join(d, name), text)
        out = os.path.join(d, "out.xlsx")
        code, so, se = run(SKILL, SCRIPT, src, "-o", out, *args)
        book = Book(out) if code == 0 else None
    return code, so, se, book


class MarkdownTest(unittest.TestCase):
    def test_each_table_is_a_sheet_named_from_its_heading(self):
        md = ("# Report\n\n## Vendors\n\n| ID | Name |\n|---|---|\n| 007 | Acme Test |\n\n"
              "```\n| not | a table |\n|---|---|\n```\n\n### Q1: Sales/Returns\n\n| a |\n|---|\n| 1 |\n")
        code, so, se, book = convert("r.md", md)
        self.assertEqual(code, 0, se)
        self.assertEqual(book.names, ["Vendors", "Q1 Sales Returns"])
        self.assertEqual(book.cells["Vendors"], {"A1": "ID", "B1": "Name", "A2": "007", "B2": "Acme Test"})
        self.assertIn("sheet name 'Q1: Sales/Returns' changed to 'Q1 Sales Returns'", se)
        self.assertIn("wrote", so)
        self.assertIn("(2 sheets", so)

    def test_cell_typing(self):
        md = ("## T\n\n| v |\n|---|\n| 42 |\n| 1,234.5 |\n| $1,200.00 |\n| 12.5% |\n| 02134 |\n"
              "| 1234567890123456 |\n| TRUE |\n| 2024-01-01 |\n| 2024-01-01T12:00 |\n| 2024-02-30 |\n| 1e3 |\n")
        code, _, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        c, f = book.cells["T"], book.fmts["T"]
        self.assertEqual([c["A%d" % r] for r in range(2, 13)],
                         [42.0, 1234.5, 1200.0, 0.125, "02134", "1234567890123456", True,
                          45292.0, 45292.5, "2024-02-30", 1000.0])
        self.assertEqual([f["A%d" % r] for r in range(2, 11)],
                         [None, "#,##0.0", '"$"#,##0.00', "0.0%", None, None, None, "yyyy-mm-dd", "yyyy-mm-dd hh:mm"])

    def test_markdown_formatting_stripped_from_cells(self):
        md = "## T\n\n| a | b |\n|---|---|\n| **bold** [link](https://example.com) | `x\\|y`<br>next |\n"
        code, _, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["T"]["A2"], "bold link")
        self.assertEqual(book.cells["T"]["B2"], "x|y\nnext")
        self.assertIn("wrapText", book.parts["xl/styles.xml"])

    def test_html_tags_removed_with_warning(self):
        code, _, se, book = convert("t.md", "## T\n\n| a |\n|---|\n| <span>kept</span> |\n")
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["T"]["A2"], "kept")
        self.assertIn("2 HTML tag(s) removed", se)

    def test_formula_text_by_default(self):
        md = "## T\n\n| n | f |\n|---|---|\n| 1 | =SUM(A2:A2) |\n"
        code, _, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["T"]["B2"], "=SUM(A2:A2)")
        self.assertIn("1 cell(s) start with '=' and were written as text", se)
        self.assertNotIn("calcPr", book.parts["xl/workbook.xml"])

    def test_formulas_flag_writes_live_formulas(self):
        md = "## T\n\n| n | f |\n|---|---|\n| 1 | =SUM(A2:A2) |\n"
        code, _, se, book = convert("t.md", md, "--formulas")
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["T"]["B2"], ("formula", "SUM(A2:A2)"))
        self.assertIn('<calcPr fullCalcOnLoad="1"/>', book.parts["xl/workbook.xml"])

    def test_header_bold_frozen_filtered(self):
        code, _, se, book = convert("t.md", "## T\n\n| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n")
        self.assertEqual(code, 0, se)
        xml = book.xml["T"]
        self.assertIn('<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>', xml)
        self.assertIn('<autoFilter ref="A1:B3"/>', xml)
        self.assertIn("'T'!$A$1:$B$3", book.parts["xl/workbook.xml"])
        header = ET.fromstring(xml).find(S + "sheetData")[0][0]
        xfs = list(ET.fromstring(book.parts["xl/styles.xml"]).find(S + "cellXfs"))
        self.assertEqual(xfs[int(header.get("s"))].get("fontId"), "1")  # the bold font

    def test_ragged_rows_and_blank_headers(self):
        md = "## T\n\n| a | |\n|---|---|\n| 1 | 2 | 3 |\n| 4 |\n"
        code, _, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        c = book.cells["T"]
        self.assertEqual((c["B1"], c["C1"], c["C2"]), ("Column 2", "Column 3", 3.0))
        self.assertNotIn("B3", c)
        self.assertIn("2 row(s) have a different cell count", se)
        self.assertIn("empty header cell(s) named Column 2, Column 3", se)

    def test_shared_strings_stored_once(self):
        code, _, se, book = convert("t.md", "## T\n\n| a |\n|---|\n| x |\n| x |\n| y |\n")
        self.assertEqual(code, 0, se)
        self.assertEqual(book.sst_unique, 3)  # a, x, y

    def test_no_tables_fails(self):
        code, _, se, _ = convert("t.md", "# Just prose\n\nNo tables.\n")
        self.assertEqual(code, 1)
        self.assertIn("has no pipe tables", se)


class TimeTest(unittest.TestCase):
    def test_times_and_durations_are_real_time_values(self):
        md = ("## T\n\n| v | w |\n|---|---|\n| 14:30 | 09:05:12 |\n| 9:05 PM | 31:00:05 |\n| 26:15 | |\n"
              "| 4:07.25 | |\n| 12:75 | |\n| 3:2 | |\n")
        code, so, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        c, f = book.cells["T"], book.fmts["T"]
        day = 86400.0
        for ref, seconds, fmt in (("A2", 14 * 3600 + 30 * 60, "hh:mm"), ("B2", 9 * 3600 + 5 * 60 + 12, "hh:mm:ss"),
                                  ("A3", 21 * 3600 + 5 * 60, "h:mm AM/PM"), ("B3", 31 * 3600 + 5, "[h]:mm:ss"),
                                  ("A4", 26 * 3600 + 15 * 60, "[h]:mm"), ("A5", 4 * 60 + 7.25, "[m]:ss.00")):
            self.assertAlmostEqual(c[ref], seconds / day, places=9, msg=ref)
            self.assertEqual(f[ref], fmt, ref)
        self.assertEqual((c["A6"], c["A7"]), ("12:75", "3:2"))  # not a time: left as written
        self.assertIn("6 times, 2 text", so)

    def test_two_part_times_are_minutes_and_seconds_beside_h_mm_ss(self):
        # 58:12 in a column that also holds 1:02:33 is 58 minutes, so it sorts before the hour
        code, _, se, book = convert("r.csv", "runner,finish,start\nA,1:02:33,09:30\nB,58:12,10:15\n")
        self.assertEqual(code, 0, se)
        c, f = book.cells["r"], book.fmts["r"]
        self.assertAlmostEqual(c["B2"], 3753 / 86400.0, places=9)
        self.assertAlmostEqual(c["B3"], 3492 / 86400.0, places=9)
        self.assertLess(c["B3"], c["B2"])
        self.assertEqual((f["B2"], f["B3"]), ("h:mm:ss", "[mm]:ss"))
        self.assertAlmostEqual(c["C3"], (10 * 60 + 15) / 1440.0, places=9)  # a column of its own: hours:minutes

    def test_json_time_strings_are_typed_like_dates(self):
        code, _, se, book = convert("rows.json", '[{"at": "07:45", "code": "0745"}]')
        self.assertEqual(code, 0, se)
        self.assertAlmostEqual(book.cells["rows"]["A2"], (7 * 60 + 45) / 1440.0, places=9)
        self.assertEqual(book.cells["rows"]["B2"], "0745")


class TotalRowTest(unittest.TestCase):
    MD = ("## Costs\n\n| Item | Fuel | Share | Note |\n|---|---|---|---|\n| a | £1,200.50 | 60% | x |\n"
          "| b | £800.25 | 40% | y |\n| **Total** | FUEL | 100% | |\n")

    def test_total_row_sits_below_the_filter_with_a_live_sum(self):
        code, so, se, book = convert("t.md", self.MD.replace("FUEL", "£2,000.75"))
        self.assertEqual(code, 0, se)
        c, xml = book.cells["Costs"], book.xml["Costs"]
        self.assertIn('<autoFilter ref="A1:D3"/>', xml)
        self.assertIn("'Costs'!$A$1:$D$3", book.parts["xl/workbook.xml"])
        self.assertNotIn("A4", c)  # a blank row keeps the total out of any sort
        self.assertEqual((c["A5"], c["B5"], c["C5"]), ("Total", ("formula", "SUM(B2:B3)"), 1.0))
        self.assertIn("<f>SUM(B2:B3)</f><v>2000.75</v>", xml)  # the result is stored, for previews
        self.assertEqual(book.fmts["Costs"]["B5"], '"£"#,##0.00')
        self.assertIn('<dimension ref="A1:D5"/>', xml)
        self.assertIn('<calcPr fullCalcOnLoad="1"/>', book.parts["xl/workbook.xml"])
        self.assertIn("2 rows + a total row x 4 cols", so)
        self.assertIn("(1 live SUM, 0 kept as written)", so)
        self.assertNotIn("WARN", se)

    def test_total_that_disagrees_with_its_rows_is_reported(self):
        code, so, se, book = convert("t.md", self.MD.replace("FUEL", "£2,007.05"))
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["Costs"]["B5"], 2007.05)
        self.assertIn("the Total row says 2,007.05 under 'Fuel' but the rows above sum to 2,000.75", se)
        self.assertIn('--sum-total "Fuel"', se)
        self.assertIn("(0 live SUM, 1 kept as written)", so)

    def test_sum_total_writes_the_sum_in_the_named_column_and_still_reports(self):
        md = ("| Item | Fuel | Avg |\n|---|---|---|\n| a | 1,200.50 | 30 |\n| b | 800.25 | 20 |\n"
              "| Total | 2,007.05 | 25 |\n")
        code, so, se, book = convert("t.md", md, "--sum-total", "fuel")
        self.assertEqual(code, 0, se)
        c = book.cells["Table 1"]
        self.assertEqual((c["B5"], c["C5"]), (("formula", "SUM(B2:B3)"), 25.0))  # the average is not a sum
        self.assertIn("<f>SUM(B2:B3)</f><v>2000.75</v>", book.xml["Table 1"])
        self.assertIn("under 'Fuel' but the rows above sum to 2,000.75; the workbook has the live SUM", se)
        self.assertIn('under \'Avg\' but the rows above sum to 50; kept as written', se)
        self.assertIn("(1 live SUM, 1 kept as written)", so)

    def test_only_a_closing_labelled_row_is_a_total(self):
        md = "## T\n\n| Quarter | Total |\n|---|---|\n| Total | 5 |\n| Q2 | 7 |\n| Q3 | 12 |\n"
        code, so, se, book = convert("t.md", md)
        self.assertEqual(code, 0, se)
        self.assertIn('<autoFilter ref="A1:B4"/>', book.xml["T"])
        self.assertEqual(book.cells["T"]["B4"], 12.0)
        self.assertNotIn("total row", so)


class CsvJsonTest(unittest.TestCase):
    def test_semicolon_csv_detected(self):
        code, so, se, book = convert("sales.csv", "region;amount;note\nNorth;1200;\"a;b\"\nSouth;3,5;x\n")
        self.assertEqual(code, 0, se)
        self.assertEqual(book.names, ["sales"])
        c = book.cells["sales"]
        self.assertEqual((c["A2"], c["B2"], c["C2"]), ("North", 1200.0, "a;b"))
        self.assertEqual(c["B3"], "3,5")
        self.assertIn("delimiter ';'", so)

    def test_tsv_and_trailing_blank_rows(self):
        code, so, se, book = convert("data.tsv", "a\tb\n1\t2\n\n\n")
        self.assertEqual(code, 0, se)
        self.assertEqual(book.cells["data"], {"A1": "a", "B1": "b", "A2": 1.0, "B2": 2.0})
        self.assertIn("1 row x 2 cols", so)

    def test_json_array_keeps_strings_as_strings(self):
        data = ('[{"id": "042", "qty": 5, "big": 12345678901234567, "ok": true, "when": "2024-01-01"},'
                ' {"id": "043", "extra": {"k": 1}}]')
        code, _, se, book = convert("rows.json", data)
        self.assertEqual(code, 0, se)
        c = book.cells["rows"]
        self.assertEqual([c[k] for k in ("A1", "B1", "C1", "D1", "E1", "F1")],
                         ["id", "qty", "big", "ok", "when", "extra"])
        self.assertEqual([c[k] for k in ("A2", "B2", "C2", "D2", "E2")],
                         ["042", 5.0, "12345678901234567", True, 45292.0])
        self.assertEqual(c["F3"], '{"k": 1}')
        self.assertNotIn("B3", c)
        self.assertIn("1 nested JSON value(s) written as JSON text", se)

    def test_json_object_of_arrays_gives_one_sheet_per_key(self):
        code, _, se, book = convert("b.json", '{"Orders": [{"n": 1}], "History": [{"n": 2}]}')
        self.assertEqual(code, 0, se)
        self.assertEqual(book.names, ["Orders", "History data"])

    def test_bad_json_fails_clearly(self):
        for text, msg in (("{oops", "is not valid JSON"), ("[]", "must be a non-empty array"),
                          ('{"a": 1}', "must be an array of objects"), ("[1, 2]", "must hold objects")):
            code, _, se, _ = convert("x.json", text)
            self.assertEqual(code, 1, text)
            self.assertIn(msg, se)
            self.assertNotIn("Traceback", se)


class CliTest(unittest.TestCase):
    def test_bad_arguments_fail_clearly(self):
        with workdir() as d:
            md = write(os.path.join(d, "a.md"), "| a |\n|---|\n| 1 |\n")
            txt = write(os.path.join(d, "a.txt"), "x")
            empty = write(os.path.join(d, "e.csv"), "\n\n")
            cases = [([md, "-o", os.path.join(d, "o.xls")], "output must end in .xlsx"),
                     ([md, "-o", os.path.join(d, "nodir", "o.xlsx")], "does not exist"),
                     ([txt, "-o", os.path.join(d, "o.xlsx")], "unsupported input type"),
                     ([os.path.join(d, "missing.csv"), "-o", os.path.join(d, "o.xlsx")], "cannot read"),
                     ([empty, "-o", os.path.join(d, "o.xlsx")], "has no rows")]
            for args, msg in cases:
                code, _, se = run(SKILL, SCRIPT, *args)
                self.assertEqual(code, 1, args)
                self.assertIn(msg, se)
                self.assertNotIn("Traceback", se)

    def test_title_goes_to_document_properties(self):
        code, _, se, book = convert("t.md", "| a |\n|---|\n| 1 |\n", "--title", "Q3 & more")
        self.assertEqual(code, 0, se)
        self.assertIn("<dc:title>Q3 &amp; more</dc:title>", book.parts["docProps/core.xml"])
        self.assertEqual(book.names, ["Table 1"])


class HelpersTest(unittest.TestCase):
    def setUp(self):
        self.m = load(SKILL, SCRIPT)

    def test_col_letter(self):
        self.assertEqual([self.m.col_letter(i) for i in (0, 25, 26, 701, 702)], ["A", "Z", "AA", "ZZ", "AAA"])

    def test_sheet_name_rules(self):
        used = set()
        sn = self.m.sheet_name
        self.assertEqual(sn("A very long heading that goes beyond thirty one characters", "T", used),
                         ("A very long heading that goes", True))
        self.assertEqual(sn("Dup", "T", used), ("Dup", False))
        self.assertEqual(sn("dup", "T", used), ("dup (2)", True))
        self.assertEqual(sn(None, "Table 4", used), ("Table 4", False))
        self.assertEqual(sn("history", "T", used), ("History data", True))
        self.assertTrue(all(len(n) <= 31 for n in used))

    def test_leading_zeros_and_long_numbers_stay_text(self):
        stats = dict.fromkeys(("numbers", "dates", "booleans", "text", "formulas", "formula_text",
                               "nested", "truncated"), 0)
        kinds = [self.m.type_text(v, False, stats, [False]).kind
                 for v in ("007", "00", "1234567890123456", "123456789012345", "1e999", "$5%")]
        self.assertEqual(kinds, ["s", "s", "s", "n", "s", "s"])


if __name__ == "__main__":
    unittest.main()
