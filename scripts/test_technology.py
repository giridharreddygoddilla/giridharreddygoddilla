"""Regression tests for chart evidence and publication."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
import technology as t


def detect(files):
    return t.analyse(files, files.__getitem__)


class Evidence(unittest.TestCase):
    def test_comments(self):
        self.assertEqual(detect({"a.py": "import pandas # SELECT id FROM x\n# import torch"}), {"Python", "Pandas"})

    def test_sql_strings(self):
        self.assertIn("SQL", detect({"a.py": "q = 'SELECT id FROM x'"}))

    def test_spark_model(self):
        self.assertIn("Machine learning", detect({"a.py": "from pyspark.ml.classification import LogisticRegression"}))

    def test_spark_table_only(self):
        self.assertNotIn("Machine learning", detect({"a.py": "from pyspark.sql import SparkSession"}))

    def test_excel_source(self):
        self.assertNotIn("Excel", detect({"d.xlsx": "", "a.py": "import pandas"}))

    def test_excel_dashboard(self):
        self.assertIn("Excel", detect({"d.xlsx": "", "a.py": "", "README.md": "Excel dashboard"}))

    def test_outputs_and_markdown(self):
        nb = {"cells": [{"cell_type": "markdown", "source": ["import keras"]},
                        {"cell_type": "code", "source": ["import pandas"], "outputs": ["import torch"]}]}
        self.assertEqual(detect({"a.ipynb": json.dumps(nb)}), {"Python", "Pandas", "Jupyter"})

    def test_chart(self):
        svg, md = t.render({"a": {"Python", "SQL"}, "b": {"Python"}, "c": {"SQL"}}, "test")
        ElementTree.fromstring(svg)
        self.assertIn("2/3 | 66.7%", md)
        self.assertIn("66.7%", svg)
        with self.assertRaises(RuntimeError):
            t.render({}, "empty")

    def test_refresh(self):
        repos = {"first": ("main", "one", 1)}
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, GITHUB_EVENT_NAME="schedule"), \
                patch.object(t, "inventory", return_value=repos), patch.object(t, "scan", return_value={"SQL"}) as scan:
            cwd = Path.cwd()
            try:
                os.chdir(folder)
                Path("assets").mkdir()
                readme = Path("README.md")
                readme.write_text("intro\n" + t.TITLE + "\n" + t.END + "\nfooter")
                t.main()
                t.main()
                self.assertEqual(scan.call_count, 1)
                repos["new"] = ("main", "two", 1)
                t.main()
                self.assertEqual(scan.call_count, 2)
                self.assertIn("2/2", readme.read_text())
                del repos["first"]
                t.main()
                self.assertNotIn("[first]", readme.read_text())
                self.assertTrue(readme.read_text().endswith("footer"))
                previous = readme.read_bytes()
                repos["new"] = ("main", "changed", 1)
                scan.side_effect = OSError("offline")
                with self.assertRaises(OSError):
                    t.main()
                self.assertEqual(readme.read_bytes(), previous)
            finally:
                os.chdir(cwd)
