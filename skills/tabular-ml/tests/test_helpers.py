"""Exercise the public CSV contracts with synthetic observations."""

import csv
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class Helpers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, name, content):
        (self.root / name).write_text(content, encoding="utf-8")

    def cli(self, script, *args, fails=False):
        result = subprocess.run(
            [sys.executable, SCRIPTS / (script + ".py"), *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=False,
        )
        if fails:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def threshold(self, *args, **kwargs):
        return self.cli(
            "threshold_search",
            "scores",
            "--tp",
            "3",
            "--fp",
            "3",
            "--tn",
            "0",
            "--fn",
            "10",
            *args,
            **kwargs,
        )

    def test_sweep_matches_exhaustive_batch_loss(self):
        rng = random.Random(501)
        observations = [(rng.randrange(2), rng.randrange(11) / 10) for _ in range(80)]
        self.write("scores", "y,p\n" + "".join(f"{y},{p}\n" for y, p in observations))
        for cap in (0, 22, 80):
            options = []
            for threshold in {p for _, p in observations} | {None}:
                flags = [
                    threshold is not None and p >= threshold for _, p in observations
                ]
                loss = sum(
                    3 if act else 10 * y for act, (y, _) in zip(flags, observations)
                )
                if sum(flags) <= cap:
                    options.append((loss, sum(flags), threshold))
            best = json.loads(self.threshold("--capacity", str(cap)).stdout)["best"]
            self.assertEqual(
                (best["total_cost"], best["flags"], best["threshold"]), min(options)
            )

    def test_ties_and_capacity(self):
        self.write("scores", "y,p\n1,1\n0,1\n0,0\n")
        result = json.loads(
            self.threshold("--capacity", "1", "--fixed", "1", "--curve", "curve").stdout
        )
        self.assertIsNone(result["best"]["threshold"])
        self.assertFalse(result["fixed"][0]["feasible"])
        self.assertEqual(result["fixed"][0]["flags"], 2)
        self.assertEqual(len((self.root / "curve").read_text().splitlines()), 4)
        self.threshold("--curve", "curve", fails=True)

    def test_equal_cost_prefers_fewer_actions(self):
        self.write("scores", "y,p\n" + "1,0.3\n" * 3 + "0,0.3\n" * 7)
        self.assertEqual(json.loads(self.threshold().stdout)["best"]["flags"], 0)

    def test_weighted_cost_and_f1(self):
        self.write("scores", "y,p,weight\n0,.9,10\n1,.8,1\n1,.7,1\n")
        result = json.loads(self.threshold("--fixed", ".7").stdout)
        self.assertIsNone(result["best"]["threshold"])
        self.assertEqual(result["fixed"][0]["total_cost"], 36)
        self.assertEqual(result["fixed"][0]["mean_cost"], 3)
        self.assertAlmostEqual(result["fixed"][0]["weighted_f1"], 2 / 7)
        self.assertEqual(result["fixed"][0]["f1"], 0.8)

    def test_weighted_f1_sweep_and_capacity(self):
        self.write("scores", "y,p,w\n1,.9,0.5\n0,.8,9\n1,.7,1\n0,.9,0\n")
        args = ("threshold_search", "scores", "--objective", "f1", "--weight", "w")
        best = json.loads(self.cli(*args).stdout)["best"]
        self.assertEqual((best["threshold"], best["weighted_f1"]), (0.9, 0.5))
        self.assertEqual(
            json.loads(self.cli(*args, "--capacity", "1").stdout)["best"]["flags"], 0
        )

    def test_invalid_weights(self):
        for w in ("-1", "nan", "inf", "0", ""):
            self.write("scores", f"y,p,sample_weight\n1,.9,{w}\n")
            self.threshold(fails=True)
        self.write("scores", "y,p,weight,sample_weight\n1,.9,1,2\n")
        self.threshold(fails=True)
        self.threshold("--weight", "missing", fails=True)

    def test_invalid_oof(self):
        for row in ("", "2,0.1", "0,nan", "1,-1", "0,1,1"):
            self.write("scores", "y,p\n" + row)
            self.threshold(fails=True)

    def select(self, content, *args, **kwargs):
        self.write("screen", "id,auc_cv,cost,features,sd\n" + content)
        return self.cli(
            "select_representatives",
            "screen",
            "--baseline",
            "b",
            "--tolerance",
            "0.05",
            *args,
            **kwargs,
        )

    def test_distinct_roles_and_frontier(self):
        screen = (
            "b,.7,9,6,.1\na,.9,8,6,.1\nc,.6,1,5,.1\ns,.89,9,5,.01\n"
            "f,.88,9,1,.02\np,.8,4,8,.1\nd,.8,5,1,.001\n"
        )
        for data in (screen, "\n".join(reversed(screen.splitlines()))):
            rows = csv.DictReader(self.select(data).stdout.splitlines())
            self.assertEqual([r["id"] for r in rows], list("bacsfp"))

    def test_exhausted_frontier(self):
        result = self.select("b,.9,1,1,0\nx,.8,1,3,0\n", "--roles", "pareto")
        self.assertIn("skipped pareto", result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 2)

    def test_invalid_screen(self):
        for value in ("b,.5,1,1,0", "x,.5,inf,1,0", "x,1.1,1,2,0"):
            self.select("b,.8,2,1,0\n" + value, fails=True)

    def validate(self, content, *args, **kwargs):
        self.write("keys", "\ufeffkey\n01\n1\n")
        self.write("pred", "key,risk,action\n" + content)
        return self.cli(
            "validate_predictions",
            "keys",
            "pred",
            "--id",
            "key",
            "--prob",
            "risk",
            "--flag",
            "action",
            "--threshold",
            ".5",
            *args,
            **kwargs,
        )

    def test_string_ids_order_and_equality(self):
        data = "1,.5,1\n01,0,0\n"
        self.validate(data, fails=True)
        self.assertEqual(
            json.loads(self.validate(data, "--unordered").stdout)["flags"], 1
        )

    def test_invalid_export(self):
        for row in ("1,.5,0", "01,1,1", "1,nan,0", "1,1.1,1", "2,.7,1", ""):
            self.validate("01,0,0\n" + row, fails=True)
