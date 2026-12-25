import io
import json
import re
import unittest
from collections import Counter
from contextlib import redirect_stderr
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

import calculator
from calculator.__main__ import main
from calculator.calculation import _band, _decimal, _FIT
from calculator.snapshot import Assumption


PACKAGE = Path(__file__).resolve().parents[2] / "calculator_spec" / "package"
RISK = PACKAGE / "snapshot" / "risk_export.jsonld"
RULES = PACKAGE / "snapshot" / "rule_export.jsonld"
S, U, D = "Satisfied", "Unknown", "Dissatisfied"


class CalculatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = calculator.load_snapshot(RISK, RULES)

    def test_weights_and_matrices(self):
        bands = ("Low", "Medium", "High")
        likelihoods = ("Very Unlikely", "Unlikely", "Possible", "Likely", "Very Likely")
        impacts = ("Negligible", "Moderate", "Critical", "Disastrous")
        likelihood_rows = (
            ("Very Unlikely", "Unlikely", "Possible"),
            ("Unlikely", "Possible", "Likely"),
            ("Possible", "Likely", "Very Likely"),
        )
        risk_rows = (
            ("Minor", "Minor", "Minor", "Moderate"),
            ("Minor", "Moderate", "Moderate", "Moderate"),
            ("Minor", "Moderate", "Moderate", "Significant"),
            ("Minor", "Moderate", "Significant", "Major"),
            ("Moderate", "Significant", "Major", "Major"),
        )
        self.assertEqual(self.snapshot.likelihood_matrix, {
            (band, other): value
            for band, row in zip(bands, likelihood_rows) for other, value in zip(bands, row)
        })
        self.assertEqual(self.snapshot.risk_matrix, {
            (likelihood, impact): value
            for likelihood, row in zip(likelihoods, risk_rows) for impact, value in zip(impacts, row)
        })
        total = Fraction(1, 10)
        epsilon = Fraction(1, 10**30)
        for score, expected in (
            (0, "High"), (total / 3 - epsilon, "High"), (total / 3, "Medium"),
            (total * 2 / 3 - epsilon, "Medium"), (total * 2 / 3, "Low"), (total, "Low"),
        ):
            with self.subTest(score=score):
                self.assertEqual(_band(Fraction(score), total), expected)
        self.assertEqual(_band(Fraction(0), Fraction(0)), "Low")
        self.assertEqual(_decimal(Fraction("0.000000000000000000000000000000000250")), "0.00000000000000000000000000000000025")

    def test_assumptions_with_presence_and_absence_and_overrides(self):
        no_traits = calculator.states({"traits": []}, self.snapshot)["assumption_states"]
        self.assertEqual(no_traits["NET-1"], S)
        self.assertEqual(no_traits["RTS-3"], U)
        self.assertEqual(no_traits["RTS-4"], U)
        result = calculator.states({
            "traits": ["cap_drop_all", "cap_add_CAP_SYS_ADMIN", "host_pid", "external_network", "unused"],
            "overrides": {"NET-1": U, "NET": S},
        }, self.snapshot)
        self.assertEqual(result["assumption_states"]["RTS-3"], D)
        self.assertEqual(result["assumption_states"]["NET-1"], U)
        self.assertEqual(result["assumption_states"]["NET-2"], S)
        self.assertEqual(result["ignored_traits"], ["unused"])

    def test_fitting_points_for_all_pairs(self):
        names = (S, U, D)
        snapshot = replace(
            self.snapshot, assumptions={"EX-1": Assumption(frozenset(), frozenset())},
            profiles={f"csro:{name}": {"EX-1": name} for name in names},
        )
        for actual, expected in zip(names, ((3, 2, 0), (1, 3, 1), (0, 2, 3))):
            scores = calculator.scenario({"assumption_states": {"EX-1": actual}}, snapshot)
            by_id = {row["scenario"]: row for row in scores["scores"]}
            self.assertEqual(tuple(by_id[f"csro:{name}"]["points"] for name in names), expected)
            self.assertEqual(scores["selected"], f"csro:{actual}")
            self.assertEqual(scores["tie_stage"], "none")

    def test_tie_breaks_by_exact_matches_then_snapshot_order(self):
        assumptions = {
            f"EX-{i}": Assumption(frozenset(), frozenset()) for i in range(1, 4)
        }
        profile = dict.fromkeys(assumptions, S)
        fewer = dict.fromkeys(assumptions, U)                     # 6 points; zero matches
        more = dict(zip(assumptions, (S, S, D)))                  # 6 points; two matches
        profiles = {"csro:First": fewer, "csro:ZLast": more}
        snapshot = replace(self.snapshot, assumptions=assumptions, profiles=profiles)
        result = calculator.scenario({"assumption_states": profile}, snapshot)
        self.assertEqual((result["selected"], result["tie_stage"]), ("csro:ZLast", "exact_matches"))
        profiles["csro:AFirst"] = more
        result = calculator.scenario({"assumption_states": profile}, snapshot)
        self.assertEqual((result["selected"], result["tie_stage"]), ("csro:ZLast", "order"))
        self.assertEqual([row["scenario"] for row in result["scores"]],
                         ["csro:AFirst", "csro:First", "csro:ZLast"])

    def test_profile_ratings_and_multiple_impacts(self):
        selected = "csro:BasicScenario"
        by_scenario = calculator.ratings({"scenario": selected}, self.snapshot)
        by_profile = calculator.ratings({"profile": self.snapshot.profiles[selected]}, self.snapshot)
        for scenario_row, profile_row in zip(by_scenario["techniques"], by_profile["techniques"], strict=True):
            for key in ("technique", "likelihood", "exploitability", "exposure"):
                self.assertEqual(scenario_row[key], profile_row[key])
            self.assertTrue(all(risk["impact"] is None for risk in profile_row["risks"]))
        selected_technique = "csro:ContainerKernelModuleLoading"
        scenario_row = next(row for row in by_scenario["techniques"] if row["technique"] == selected_technique)
        profile_row = next(row for row in by_profile["techniques"] if row["technique"] == selected_technique)
        self.assertEqual(len(scenario_row["risks"]), 2)
        self.assertEqual([risk["impact_rating"] for risk in profile_row["risks"]], ["Disastrous"])

    def test_action_requires_all_traits_and_matches_scenario(self):
        data = {"scenario": "csro:BasicScenario", "traits": ["host_pid"]}
        self.assertEqual(calculator.actions(data, self.snapshot), {"actions": []})
        data["traits"].append("cap_add_CAP_SYS_PTRACE")
        actions = calculator.actions(data, self.snapshot)["actions"]
        self.assertEqual({row["technique"] for row in actions}, {
            "csro:ContainerPtraceInjection", "csro:ContainerPtraceProcessDiscovery",
        })
        self.assertTrue(all(self.snapshot.actions[row["action"]].scenario == data["scenario"] for row in actions))

    def test_link_check_derives_positive_union_without_changing_treatment_source(self):
        checked = calculator.link_check(None, self.snapshot)
        self.assertEqual(checked, {"risks_checked": 22 * 16, "differences": []})
        data = {"scenario": "csro:BasicScenario", "traits": ["host_cgroup"]}
        row = calculator.actions(data, self.snapshot)["actions"][0]
        impact = row["impacts"][0]
        risk = self.snapshot.impacts[impact].risk
        linked = self.snapshot.risk_links[risk]
        removed = sorted(linked)[0]
        added = sorted(self.snapshot.treatment_assumptions.keys() - linked)[0]
        changed = replace(self.snapshot, risk_links={
            **self.snapshot.risk_links, risk: (linked - {removed}) | {added},
        })
        self.assertEqual(calculator.link_check(None, changed)["differences"], [
            {"risk": risk, "only_in_snapshot": [added], "only_derived": [removed]},
        ])
        profile = dict.fromkeys(self.snapshot.assumptions, U)
        profile[self.snapshot.treatment_assumptions[sorted(linked - {removed})[0]]] = S
        data["assumption_states"] = profile
        treatments = next(row["treatments"] for row in calculator.treatments(data, changed)["risks"]
                          if row["impact"] == impact)
        retained = {row["treatment"] for row in treatments}
        self.assertIn(added, retained)
        self.assertNotIn(removed, retained)
        self.assertEqual(len(retained), len(linked) - 1)

    def test_worked_example(self):
        data = {
            "service_id": "analyzer",
            "traits": [
                "host_pid", "host_cgroup", "cap_add_CAP_SYS_PTRACE", "non-root_user",
                "external_network", "privileged_host_volume", "cap_drop_all",
                "dockerfile_unpinned_packages", "dockerfile_analyzed",
            ],
            "overrides": {"IMG": S, "CIC": S, "CIC-5": D, "NET-2": D, "RTS-4": D},
        }
        before = calculator.states({"traits": data["traits"]}, self.snapshot)["assumption_states"]
        self.assertEqual({key: value for key, value in before.items() if value != U},
                         {"NET-1": D, "RTS-1": S, "RTS-3": S})
        output = calculator.all(data, self.snapshot)
        evaluated = output["assumption_states"]
        self.assertEqual(Counter(evaluated.values()), {S: 13, U: 28, D: 4})
        selected = "csro:ImageSecurityFocusedScenario"
        self.assertEqual(output["scenario"]["selected"], selected)
        self.assertEqual(len(output["scenario"]["scores"]), 22)
        winning = next(row for row in output["scenario"]["scores"] if row["scenario"] == selected)
        self.assertEqual((winning["points"], winning["exact_matches"]), (119, 35))
        candidate = self.snapshot.profiles[selected]
        pairs = Counter((candidate[key], value) for key, value in evaluated.items())
        self.assertEqual(pairs[U, U], 24)
        self.assertEqual(pairs[U, S] + pairs[U, D], 5)
        self.assertEqual(pairs[S, U] + pairs[D, U], 4)
        self.assertEqual(pairs[S, D] + pairs[D, S], 1)

        ptrace, cgroup = "csro:ContainerPtraceInjection", "csro:ContainerCgroupDoS"
        appendix = (PACKAGE / "specification" / "appendix_extract.tex").read_text(encoding="utf-8")
        rows = re.findall(r"^([A-Z]+-\d+) & ([SUD]) & ([SUD]) & (\d+) & (\d+) & (\d+) ", appendix, re.M)
        self.assertEqual(len(rows), 45)
        for key, deployed, in_scenario, fit, ptrace_weight, cgroup_weight in rows:
            with self.subTest(assumption=key):
                self.assertEqual(evaluated[key][0], deployed)
                self.assertEqual(candidate[key][0], in_scenario)
                self.assertEqual(_FIT[candidate[key]][evaluated[key]], int(fit))
                self.assertEqual(self.snapshot.exposure_weights[ptrace][key], int(ptrace_weight))
                self.assertEqual(self.snapshot.exposure_weights[cgroup][key], int(cgroup_weight))

        technique_ratings = {row["technique"]: row for row in output["ratings"]["techniques"]}
        self.assertEqual(technique_ratings[ptrace]["exposure"],
                         {"score": "32.5", "total_weight": "53", "rating": "Medium"})
        self.assertEqual(technique_ratings[cgroup]["exposure"],
                         {"score": "54", "total_weight": "78", "rating": "Low"})
        for technique in (ptrace, cgroup):
            self.assertEqual(technique_ratings[technique]["exploitability"]["rating"], "Low")
        self.assertEqual(2 * Fraction(technique_ratings[ptrace]["exposure"]["total_weight"]) / 3,
                         Fraction(106, 3))
        self.assertEqual(2 * Fraction(technique_ratings[cgroup]["exposure"]["total_weight"]) / 3, 52)

        actions = {row["technique"]: row for row in output["actions"]}
        expected = {
            ptrace: ("Disastrous", "Unlikely", "Moderate"),
            "csro:ContainerDataFromLocalSystem": ("Moderate", "Unlikely", "Moderate"),
            "csro:ContainerExploitPublicFacingApp": ("Critical", "Unlikely", "Moderate"),
            cgroup: ("Critical", "Very Unlikely", "Minor"),
            "csro:ContainerCgroupResourceHijacking": ("Moderate", "Very Unlikely", "Minor"),
            "csro:ContainerPtraceProcessDiscovery": ("Moderate", "Unlikely", "Moderate"),
        }
        self.assertEqual(len(output["actions"]), 6)
        self.assertEqual(set(actions), set(expected))
        for key, row in actions.items():
            (result,) = row["risks"]
            self.assertEqual(tuple(result[field] for field in ("impact_rating", "likelihood", "risk_level")),
                             expected[key])
        deployment_treatments = {
            key: {row["assumption"]: row for row in value["risks"][0]["treatments"]}
            for key, value in actions.items()
        }
        self.assertNotIn("RTS-1", deployment_treatments[ptrace])
        expected_treatments = {
            "RTS-4": (D, "3", "0", 2), "RTS-2": (U, "2", "0", 3),
            "NET-1": (D, "0", "2", 6), "NET-2": (D, "0", "2", 6),
            "AUTH-1": (U, "0", "2", 6), "MON-2": (U, "0", "3", 6), "CIC-5": (D, "2", "2", 5),
        }
        for key, expected in expected_treatments.items():
            row = deployment_treatments[ptrace][key]
            count = sum(key in treatments for treatments in deployment_treatments.values())
            self.assertEqual((row["state"], row["exploitability_weight"], row["exposure_weight"], count),
                             expected)
        segmentation = deployment_treatments["csro:ContainerExploitPublicFacingApp"]["NET-1"]
        self.assertEqual((segmentation["exploitability_weight"], segmentation["exposure_weight"]),
                         ("2", "3"))

    def test_cli_serialization_and_errors(self):
        input_path = PACKAGE / "interface.md"
        output_path = Path(__file__).with_name("output-not-written.json")
        options = ["--risk-export", str(RISK), "--rule-export", str(RULES),
                   "--input", str(input_path), "--output", str(output_path)]
        read = Path.read_text

        def fake_read(path, *args, **kwargs):
            if path == input_path:
                return content
            return read(path, *args, **kwargs)

        with patch.object(Path, "read_text", fake_read), patch.object(Path, "write_text") as write:
            content = '{"traits":["ä-example"]}'
            self.assertEqual(main(["states", *options]), 0)
            serialized = write.call_args.args[0]
            self.assertIn('"ä-example"', serialized)
            self.assertEqual(serialized, json.dumps(
                json.loads(serialized), ensure_ascii=False, sort_keys=True, indent=2) + "\n")
            for command, content, offending in (
                ("states", '{"traits":[],"overrides":{"NET-99":"Unknown"}}', "NET-99"),
                ("states", '{"traits":[],"overrides":{"NOTREAL":"Unknown"}}', "NOTREAL"),
                ("states", '{"traits":[],"overrides":{"NET":"Maybe"}}', "Maybe"),
                ("states", '{"traits":NaN}', "NaN"),
                ("states", '{"traits":wrong}', "wrong"),
                ("ratings", '{"scenario":"csro:NoSuchScenario"}', "csro:NoSuchScenario"),
            ):
                with self.subTest(content=content), redirect_stderr(io.StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as caught:
                        main([command, *options])
                    self.assertEqual(caught.exception.code, 2)
                    self.assertIn(offending, stderr.getvalue())
            self.assertEqual(write.call_count, 1)


if __name__ == "__main__":
    unittest.main()
