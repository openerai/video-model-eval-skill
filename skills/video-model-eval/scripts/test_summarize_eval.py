"""Regression tests with synthetic records, not observed model results."""
import copy
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("summary", Path(__file__).with_name("summarize_eval.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture():
    c = {"input_mode":"T2V", "track":"common", "duration_s":10, "aspect_ratio":"9:16",
         "resolution":"1080x1920", "fps":24, "audio":False, "auto_enhance":"off",
         "postprocess":"none", "prompt_en":"A person sets down a mug.", "inputs":[]}
    t = {"test_id":"T1", "version":"1", "condition_id":"c1", "layer":"diagnostic",
         "primary_axis":"contact", "weights":{"contact":2,"visual":1}, "planned_repeats":3,
         "required_conditions":{"g1":"move", "g2":"release"}, "condition":c}
    r = {"run_id":"r1", "test_id":"T1", "model":"SYNTHETIC-v1", "platform":"fixture",
         "date":"2026-11-12", "status":"generated", "actual_condition":copy.deepcopy(c),
         "video":"synthetic.mp4", "review_status":"reviewed",
         "observation":{"method":"full_video", "evaluator":"synthetic", "ranges_s":[[0,10]]},
         "checks":{"objects":"pass","event":"pass","g1":"pass","g2":"pass"},
         "axes":{"contact":{"score":4,"evidence":"Synthetic contact evidence"},
                 "visual":{"score":2,"evidence":"Synthetic visual evidence"}}, "errors":[]}
    return {"schema_version":1,"protocol_id":"synthetic-test","tests":[t],"runs":[r]}


class SummaryTests(unittest.TestCase):
    def test_weighted_score_and_gate(self):
        d=fixture(); s=module.summarize(d)["groups"][0]
        self.assertAlmostEqual(s["runs"][0]["manual_score_100"], 100*10/12)
        self.assertEqual(s["core_pass"],1)
        d["runs"][0]["checks"]["g2"]="fail"
        self.assertEqual(module.summarize(d)["groups"][0]["core_fail"],1)

    def test_na_is_not_zero_and_totals_split(self):
        d=fixture(); r=copy.deepcopy(d["runs"][0]); r["run_id"]="r2"
        r["axes"]["visual"]={"score":None,"na_reason":"not_observed"}; d["runs"].append(r)
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["axes"]["visual"]["n"],1)
        self.assertEqual(len(s["manual_totals_by_scored_axes"]),2)
        self.assertEqual(s["runs"][1]["manual_score_100"],100)
        self.assertEqual(s["runs"][1]["axis_coverage"],.5)

    def test_non_generated_no_quality_score(self):
        d=fixture(); d["runs"][0]["status"]="timeout"
        with self.assertRaises(ValueError): module.validate(d)
        r=d["runs"][0]; r["axes"]={}; r["checks"]={}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["core_denominator"],0)
        self.assertIsNone(s["core_success_rate"])

    def test_unobserved_does_not_pass(self):
        d=fixture(); d["runs"][0]["checks"]["g1"]="not_observed"
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["core_unobserved"],1); self.assertEqual(s["core_denominator"],0)

    def test_frames_cannot_score_motion_or_contact(self):
        d=fixture(); d["runs"][0]["observation"]["method"]="frames"
        with self.assertRaises(ValueError): module.validate(d)
        d["runs"][0]["axes"]["contact"]={"score":None,"na_reason":"not_observed"}
        self.assertEqual(module.summarize(d)["groups"][0]["core_unobserved"],1)

    def test_partial_not_full_and_fail_still_counts(self):
        d=fixture(); r=d["runs"][0]; r["observation"]={"method":"partial_video","evaluator":"synthetic","ranges_s":[[1,4]]}
        self.assertEqual(module.summarize(d)["groups"][0]["core_unobserved"],1)
        r["checks"]["g1"]="fail"
        self.assertEqual(module.summarize(d)["groups"][0]["core_fail"],1)

    def test_changed_prompt_separate_condition(self):
        d=fixture(); r=copy.deepcopy(d["runs"][0]); r["run_id"]="r2"; r["actual_condition"]["prompt_en"]+=" New detail."
        d["runs"].append(r); self.assertEqual(len(module.summarize(d)["groups"]),2)

    def test_invalid_numeric_and_duplicates(self):
        for value in (True, -1, 5, float("nan")):
            d=fixture(); d["runs"][0]["axes"]["contact"]["score"]=value
            with self.assertRaises(ValueError): module.validate(d)
        d=fixture(); d["runs"].append(copy.deepcopy(d["runs"][0]))
        with self.assertRaises(ValueError): module.validate(d)

    def test_full_coverage_required(self):
        d=fixture(); d["runs"][0]["observation"]["ranges_s"]=[[0,3],[4,10]]
        with self.assertRaises(ValueError): module.validate(d)

    def test_invalid_error_time(self):
        d=fixture(); d["runs"][0]["errors"]=[{"start_s":8,"end_s":12,"code":"CONTACT","observation":"Synthetic"}]
        with self.assertRaises(ValueError): module.validate(d)

    def test_empty_results_are_not_failure(self):
        d=fixture(); d["runs"]=[]; s=module.summarize(d)
        self.assertEqual(s["groups"],[]); self.assertEqual(s["no_runs_tests"],["T1"])

    def test_unknown_conditions_warn(self):
        d=fixture(); d["runs"][0]["actual_condition"]["fps"]=None
        self.assertTrue(any("unverified" in x for x in module.summarize(d)["groups"][0]["warnings"]))

    def test_unknown_timecode_requires_reason(self):
        d=fixture(); error={"start_s":None,"end_s":None,"code":"CONTACT","observation":"Synthetic"}
        d["runs"][0]["errors"]=[error]
        with self.assertRaises(ValueError): module.validate(d)
        error["timecode_note"]="Original timestamp unavailable"
        module.validate(d)

    def test_not_run_is_not_an_attempt(self):
        d=fixture(); r=d["runs"][0]; r["status"]="not_run"; r["axes"]={}; r["checks"]={}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["attempts"],0); self.assertEqual(s["records"],1)


if __name__ == "__main__":
    unittest.main()
