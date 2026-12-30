"""Offline tests of the benchmark, its book fixture, and the agent evaluator."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

import agent_eval
import fixture
import run


def recording():
    rows = []
    for i, app in enumerate(("Leaf", "Books", "Books", "Leaf", "Leaf", "Books")):
        row = dict(app=app, pair=i // 2 + 1, launch_ms=300, main_mib=40,
                   peak_main_mib=60, attributed_mib=90)
        if app == "Leaf":
            row.update(launch_ms=120, preloaded=True, first_page_count=9,
                       shelf_ms=205, cover_hit=False, book_open_ms=40)
        rows.append(row)
    return {"versions": {"Leaf": "11"}, "samples": rows, "status": "PASS"}


class UnitTests(unittest.TestCase):
    def test_launch_budget_counts_only_misses(self):
        def trial(n, main, appkit, launch):
            return dict(app='Leaf', pair=n, launch_ms=launch,
                        timeline_ms=dict(main=main, appkit=appkit, delegate=150, window=170, shelf=180))
        report = "\n".join(run.launch_phases([trial(1, 40, 99, 144.9),
                                                trial(2, 60, 120, 145), trial(3, 145, 149, 151)]))
        self.assertIn("Of 2 missed launches, 1 reached", report)
        self.assertIn("and 1 had reached", report)
        self.assertIn("entry in 1 of these misses", report)

    def test_launch_intervals_end_at_observed_signal(self):
        row = recording()["samples"][0]
        row["timeline_ms"] = dict(main=45, appkit=94, run=96, delegate=151, window=174, shelf=196)
        self.assertEqual(run.launch_phases([row])[-1], "| 1 | 45.00 | 49.00 | 2.00 | 24.00 |")

    def test_thread_time_is_a_duration_not_a_launch_timestamp(self):
        row = recording()["samples"][0]
        row["timeline_ms"] = dict(main=60, appkit=136, delegate=155, window=186, shelf=205)
        self.assertNotIn("Off CPU", "\n".join(run.launch_phases([row])))
        row["startup_thread_ms"] = 21.5
        self.assertEqual(run.launch_phases([row])[-1], "| 1 | 76.0 | 21.5 | 54.5 |")

    def test_median_separates_apps_and_resists_outliers(self):
        rows = recording()["samples"]
        rows[0]["launch_ms"] = 1200
        medians = run.median(rows)
        self.assertEqual(medians["Leaf"]["launch_ms"], 120)
        self.assertEqual(medians["Books"]["launch_ms"], 300)

    def test_noise_allowance_uses_larger_of_absolute_and_relative_limits(self):
        for old, boundary in [(100, 180), (400, 500)]:
            with self.subTest(old=old):
                baseline = {"Leaf": {"launch_ms": old}}
                self.assertEqual(run.check({"Leaf": {"launch_ms": boundary}}, baseline), [])
                self.assertEqual(run.check({"Leaf": {"launch_ms": boundary + 1}}, baseline),
                                 ["Launch (ms)"])

    def test_missing_baseline_metric_is_not_silently_ignored(self):
        with self.assertRaises(ValueError):
            run.check({"Leaf": {}}, {"Leaf": {"main_mib": 50}})

    def test_epub_container_manifest_and_spine(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.epub"
            fixture.make_book(path)
            with zipfile.ZipFile(path) as book:
                first = book.infolist()[0]
                self.assertEqual((first.filename, first.compress_type),
                                 ("mimetype", zipfile.ZIP_STORED))
                self.assertEqual(book.read(first), b"application/epub+zip")
                container = ET.fromstring(book.read("META-INF/container.xml"))
                opf = container.find(".//{*}rootfile").attrib["full-path"]
                package = ET.fromstring(book.read(opf))
                entries = {e.attrib["id"]: e.attrib["href"]
                           for e in package.findall(".//{*}item")}
                spine = package.findall(".//{*}itemref")
                self.assertEqual(len(spine), 24)
                for i, ref in enumerate(spine):
                    chapter = Path(opf).parent / entries[ref.attrib["idref"]]
                    body = ET.fromstring(book.read(chapter.as_posix()))
                    self.assertEqual(body.find(".//{*}h1").text, f"Morning {i + 1}")
                    self.assertEqual(len(body.findall(".//{*}p")), 95)


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.report = recording()
        self.baseline = {"median": run.median(self.report["samples"])}

    def evaluate(self):
        return agent_eval.evaluate(self.report, self.baseline)

    def test_strict_launch_target_even_when_recorded_status_is_pass(self):
        for row in self.report["samples"]:
            if row["app"] == "Leaf":
                row["launch_ms"] = 145
        self.assertEqual(self.evaluate()["issues"], ["Launch target missed"])

    def test_single_slow_launch(self):
        self.report["samples"][0]["launch_ms"] = 145
        self.assertEqual(self.evaluate()["status"], "PASS")
        strict = agent_eval.evaluate(self.report, self.baseline, every_launch=True)
        self.assertEqual(strict["status"], "REGRESSION")
        self.assertEqual(strict["missed_pairs"], [1])
        self.assertEqual(strict["slowest_launch_ms"], 145)

    def test_reader_warmup_and_pagination(self):
        self.report["samples"][0].update(preloaded=False, first_page_count=1)
        self.assertEqual(len(self.evaluate()["issues"]), 2)

    def test_helper_memory_regression(self):
        for row in self.report["samples"]:
            if row["app"] == "Leaf":
                row["attributed_mib"] = 140
        self.assertEqual(self.evaluate()["issues"], ["With helpers (MiB)"])

    def test_incomplete_or_contaminated_sample(self):
        for mutation in (dict(pair=3), dict(cover_hit=True), dict(unreadable=1),
                         dict(first_page_count=0), dict(book_open_ms=float("nan")),
                         dict(main_mib=-1), dict(peak_main_mib=1)):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.report = recording()
                self.report["samples"][0].update(mutation)
                self.evaluate()

    def test_agent_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.json"
            for build, status, code in [("11", "PASS", 0), ("12", "INCOMPLETE", 2),
                                        ("11", "REGRESSION", 1)]:
                with self.subTest(status=status):
                    if code == 1:
                        self.report["samples"][0]["preloaded"] = False
                    path.write_text(json.dumps(self.report))
                    result = subprocess.run(
                        [sys.executable, "-B", agent_eval.__file__, path, "--build", build],
                        text=True, capture_output=True, check=False)
                    self.assertEqual(result.returncode, code, result.stderr + result.stdout)
                    self.assertEqual(json.loads(result.stdout)["status"], status)


class ProductionBoundaryTests(unittest.TestCase):
    def test_shipping_package_is_native_blood(self):
        source = Path(__file__).resolve().parents[1] / "Source"
        forbidden = {".m", ".mm", ".c", ".cpp", ".swift", ".js", ".mjs", ".wasm"}
        self.assertEqual([str(p.relative_to(source)) for p in source.rglob("*")
                          if p.suffix.lower() in forbidden and ".build" not in p.parts], [])
        for manifest in source.rglob("package.blood"):
            self.assertNotIn("c_sources:", manifest.read_text())
        bindings = (source / "web.blood").read_text()
        self.assertIn("Web.script(config,false)", bindings)
        self.assertNotIn("evaluateJavaScript:", (source / "package.blood").read_text())

    def test_reader_has_no_executable_markup(self):
        from html.parser import HTMLParser
        template = Path(__file__).resolve().parents[1] / "Source/index.html"
        text = template.read_text()
        self.assertIn("script-src 'none'", text)
        problems = []

        class TemplateParser(HTMLParser):
            def handle_starttag(self, tag, attrs):
                if tag in {"script", "iframe", "object", "embed"}:
                    problems.append(tag)
                for name, value in attrs:
                    if name.startswith("on") or (value or "").strip().lower().startswith("javascript:"):
                        problems.append(name)

        parser = TemplateParser()
        parser.feed(text)
        parser.close()
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
