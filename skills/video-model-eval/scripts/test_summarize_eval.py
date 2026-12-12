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

    # --- production adoption, cost, latency (added 2026-11-28) ---
    def production_fixture(self):
        d=fixture(); base=d["runs"][0]
        base.update(production={"decision":"keep","usable_ranges_s":[[0,10]]}, cost={"value":2.0,"unit":"USD"}, generation_seconds=60)
        trim=copy.deepcopy(base); trim.update(run_id="r2", production={"decision":"trim","usable_ranges_s":[[1,4],[3,6]]}, generation_seconds=120)
        rej=copy.deepcopy(base); rej.update(run_id="r3", production={"decision":"reject","usable_ranges_s":[]}, generation_seconds=90)
        rej["checks"]["g1"]="fail"
        err={"run_id":"r4","test_id":"T1","model":"SYNTHETIC-v1","platform":"fixture","date":"2026-11-12",
             "status":"execution_error","cost":{"value":2.0,"unit":"USD"},"generation_seconds":30}
        d["runs"]+= [trim, rej, err]
        return d

    def test_keeper_rate_usable_seconds_and_cost(self):
        p=module.summarize(self.production_fixture())["groups"][0]["production"]
        self.assertEqual(p["submitted_attempts"],4)
        self.assertEqual(p["keeper_count"],2); self.assertAlmostEqual(p["keeper_rate"],.5)
        self.assertAlmostEqual(p["usable_seconds"],15.0)  # 10 + merged [1,6]
        self.assertEqual(p["cost_total"],8.0); self.assertEqual(p["cost_unit"],"USD")
        self.assertAlmostEqual(p["cost_per_usable_second"],8/15)
        self.assertEqual(p["generation_seconds"]["n"],4)
        self.assertEqual(p["generation_seconds"]["p50"],75); self.assertEqual(p["generation_seconds"]["p90_nearest_rank"],120)

    def test_keeper_rate_null_until_all_decided(self):
        d=self.production_fixture(); del d["runs"][1]["production"]
        s=module.summarize(d)["groups"][0]
        self.assertIsNone(s["production"]["keeper_rate"]); self.assertIsNone(s["production"]["cost_per_usable_second"])
        self.assertTrue(any(w.startswith("adoption decisions incomplete") for w in s["warnings"]))

    def test_mixed_or_missing_cost_not_summed(self):
        d=self.production_fixture(); d["runs"][1]["cost"]={"value":300,"unit":"credits"}
        s=module.summarize(d)["groups"][0]
        self.assertIsNone(s["production"]["cost_total"]); self.assertEqual(s["production"]["cost_note"],"mixed_units")
        d=self.production_fixture(); d["runs"][3]["cost"]={"value":None,"unit":None}
        self.assertEqual(module.summarize(d)["groups"][0]["production"]["cost_note"],"incomplete")

    def test_zero_usable_seconds_is_not_free(self):
        d=fixture(); d["runs"][0].update(production={"decision":"reject","usable_ranges_s":[]}, cost={"value":1.0,"unit":"USD"})
        p=module.summarize(d)["groups"][0]["production"]
        self.assertEqual(p["keeper_rate"],0); self.assertIsNone(p["cost_per_usable_second"]); self.assertEqual(p["cost_note"],"no_usable_seconds")

    def test_kept_despite_core_fail_is_reported(self):
        d=fixture(); d["runs"][0]["checks"]["g1"]="fail"; d["runs"][0]["production"]={"decision":"trim","usable_ranges_s":[[0,2]]}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["production"]["kept_despite_core_fail"],1); self.assertEqual(s["core_fail"],1)

    def test_invalid_decisions_rejected(self):
        cases=[{"decision":"keep","usable_ranges_s":[]}, {"decision":"reject","usable_ranges_s":[[0,1]]},
               {"decision":"maybe","usable_ranges_s":[]}, {"decision":"trim","usable_ranges_s":[[0,12]]}]
        for prod in cases:
            d=fixture(); d["runs"][0]["production"]=prod
            with self.assertRaises(ValueError): module.validate(d)
        d=fixture(); r=d["runs"][0]; r["review_status"]="not_observed"; r["checks"]={}; r["axes"]={}
        r["production"]={"decision":"keep","usable_ranges_s":[[0,10]]}
        with self.assertRaises(ValueError): module.validate(d)
        d=fixture(); d["runs"][0]["cost"]={"value":1,"unit":None}
        with self.assertRaises(ValueError): module.validate(d)

    def test_edit_axes_only_for_edit_modes(self):
        d=fixture(); t=d["tests"][0]; t["weights"]={"edit_fidelity":2,"source_preservation":2}; t["primary_axis"]="edit_fidelity"
        with self.assertRaises(ValueError): module.validate(d)
        for c in (t["condition"], d["runs"][0]["actual_condition"]):
            c["input_mode"]="V2V"; c["inputs"]=[{"file":"source.mp4","role":"source_video","slot":"video","sha256":None}]
        d["runs"][0]["axes"]={"edit_fidelity":{"score":3,"evidence":"Synthetic edit"},"source_preservation":{"score":1,"evidence":"Synthetic drift"}}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["axes"]["source_preservation"]["median"],1)

    def test_new_error_codes_accepted(self):
        d=fixture()
        d["runs"][0]["errors"]=[{"start_s":9.5,"end_s":10,"code":code,"observation":"Synthetic"} for code in ("TIMING","ART","NEG","CUT","MORPH")]
        module.validate(d)
        d["runs"][0]["errors"][0]["code"]="UNKNOWN"
        with self.assertRaises(ValueError): module.validate(d)

    # --- v2.1: production axes, delivery gate, labor minutes ---
    def test_text_sync_continuity_axes_accepted(self):
        d=fixture(); t=d["tests"][0]; t["weights"]={"sync":2,"text":1,"continuity":1}; t["primary_axis"]="sync"
        t["condition"]["audio"]=d["runs"][0]["actual_condition"]["audio"]=True
        d["runs"][0]["observation"]["audio_reviewed"]=True
        d["runs"][0]["axes"]={"sync":{"score":2,"evidence":"Synthetic 3-frame offset"},"text":{"score":4,"evidence":"Synthetic label"},
                             "continuity":{"score":None,"na_reason":"unsupported"}}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["axes"]["sync"]["median"],2); self.assertEqual(s["axes"]["continuity"]["na_reasons"],{"unsupported":1})
        t["weights"]={"delivery":1,"sync":1}
        with self.assertRaises(ValueError): module.validate(d)

    def test_delivery_gate_counts_and_warning(self):
        d=self.production_fixture()
        d["runs"][0]["delivery_checks"]={"D1":"fail","D2":"pass","D7":"not_checked"}
        d["runs"][2]["delivery_checks"]={"D1":"pass"}
        s=module.summarize(d)["groups"][0]
        self.assertEqual(s["production"]["delivery"],{"checked_runs":2,"failed_runs":1,"fail_counts":{"D1":1},"kept_despite_delivery_fail":1})
        self.assertTrue(any(w.startswith("kept despite delivery fail") for w in s["warnings"]))
        for bad in ({"D8":"pass"},{"D1":"ok"}):
            d=fixture(); d["runs"][0]["delivery_checks"]=bad
            with self.assertRaises(ValueError): module.validate(d)
        d=fixture(); r=d["runs"][0]; r.update(status="refused", axes={}, checks={}, delivery_checks={"D1":"fail"})
        with self.assertRaises(ValueError): module.validate(d)

    def test_labor_minutes_per_usable_second(self):
        d=self.production_fixture()
        d["runs"][0]["production"].update(review_minutes=4, fix_minutes=15)
        d["runs"][1]["production"].update(review_minutes=4, fix_minutes=None)
        d["runs"][2]["production"].update(review_minutes=3)
        lab=module.summarize(d)["groups"][0]["production"]["labor_minutes"]
        self.assertEqual(lab["runs_recorded"],3); self.assertEqual(lab["total"],26); self.assertAlmostEqual(lab["per_usable_second"],26/15)
        d["runs"][0]["production"]["review_minutes"]=-1
        with self.assertRaises(ValueError): module.validate(d)

    def test_shipped_templates_validate_together(self):
        import json
        assets=Path(__file__).resolve().parent.parent/"assets"
        d=json.loads((assets/"evaluation-template.json").read_text(encoding="utf-8"))
        run=json.loads((assets/"run-record-template.json").read_text(encoding="utf-8"))
        d["runs"].append(run); module.validate(d)
        self.assertEqual(module.summarize(d)["groups"][0]["attempts"],0)

    def test_comparisons_and_markdown(self):
        d=self.production_fixture(); other=copy.deepcopy(d["runs"][0]); other.update(run_id="b1", model="SYNTHETIC-v2")
        d["runs"].append(other)
        s=module.summarize(d)
        self.assertEqual(len(s["comparisons"]),1)
        self.assertEqual([m["model"] for m in s["comparisons"][0]["models"]],["SYNTHETIC-v1","SYNTHETIC-v2"])
        self.assertFalse(s["comparisons"][0]["equal_generated_counts"])
        md=module.markdown(s)
        self.assertIn("채택률",md); self.assertIn("우열을 뜻하지 않는다",md); self.assertNotIn("nan",md.lower())

    def test_no_aggregate_from_samples_or_partial_playback(self):
        d=fixture(); base=d["runs"][0]
        for method, ranges in (("frames", [[2,2]]), ("partial_video", [[1,4]])):
            r=copy.deepcopy(base); r["run_id"]=method
            r["observation"].update(method=method, ranges_s=ranges)
            r["axes"]["visual"]["score"]=4
            if method=="frames":
                r["axes"]["contact"]={"score":None,"na_reason":"not_observed"}
            d["runs"].append(r)
        g=module.summarize(d)["groups"][0]
        self.assertEqual((g["core_pass"],g["core_unobserved"]),(1,2))
        self.assertEqual((g["axes"]["visual"]["n"],g["axes"]["visual"]["median"]),(1,2))
        for row in g["runs"][1:]:
            self.assertIsNone(row["manual_score_100"])
            self.assertEqual(row["limited_scores"]["visual"],4)
        for method, ranges in (("frames", []), ("partial_video", []), ("partial_video", [[3,3]])):
            r["observation"].update(method=method, ranges_s=ranges)
            r["axes"]["contact"]={"score":None,"na_reason":"not_observed"}
            with self.assertRaises(ValueError): module.validate(d)

    def test_unobserved_primary_axis_cannot_be_replaced_by_visual_score(self):
        d=fixture(); r=d["runs"][0]
        r["axes"]["contact"]={"score":None,"na_reason":"not_observed"}
        r["axes"]["visual"]["score"]=4
        g=module.summarize(d)["groups"][0]
        self.assertEqual(g["core_unobserved"],1)
        self.assertIsNone(g["runs"][0]["manual_score_100"])
        self.assertEqual(g["axes"]["visual"]["median"],4)
        r["checks"]["g1"]="fail"
        self.assertEqual(module.summarize(d)["groups"][0]["core_fail"],1)

    def test_audio_evidence_requires_listening(self):
        d=fixture(); t=d["tests"][0]; r=d["runs"][0]
        t["primary_axis"]="sync"; t["weights"]={"audio":1,"sync":1}
        t["condition"]["audio"]=r["actual_condition"]["audio"]=True
        r["axes"]={k:{"score":4,"evidence":"Synthetic spoken phrase"} for k in t["weights"]}
        g=module.summarize(d)["groups"][0]
        self.assertEqual(g["core_unobserved"],1)
        self.assertTrue(all(not axis["n"] for axis in g["axes"].values()))
        r["observation"]["audio_reviewed"]=False
        with self.assertRaises(ValueError): module.validate(d)
        r["observation"]["audio_reviewed"]=True
        self.assertEqual(module.summarize(d)["groups"][0]["core_pass"],1)
        r["observation"]["audio_reviewed"]=False
        r["axes"]={k:{"score":None,"na_reason":"not_observed"} for k in t["weights"]}
        r["checks"]["g1"]="fail"
        self.assertEqual(module.summarize(d)["groups"][0]["core_fail"],1)

    def test_usable_seconds_require_playback_and_real_duration(self):
        d=fixture(); r=d["runs"][0]
        r["production"]={"decision":"trim","usable_ranges_s":[[0,10]]}
        r["observation"].update(method="partial_video",ranges_s=[[1,3]])
        with self.assertRaises(ValueError): module.validate(d)
        r["observation"].update(method="full_video",ranges_s=[[0,10]])
        for ranges in ([[1,1]], [[0,10.05]]):
            r["production"]["usable_ranges_s"]=ranges
            with self.assertRaises(ValueError): module.validate(d)

    def test_only_real_delivery_checks_enter_denominator(self):
        d=fixture(); d["runs"][0]["delivery_checks"]={"D3":"not_checked","D4":"not_checked"}
        self.assertEqual(module.summarize(d)["groups"][0]["production"]["delivery"]["checked_runs"],0)

    def test_controls_and_enhancement_split_repeats_but_seed_does_not(self):
        d=fixture(); base=d["runs"][0]
        base["generation_settings"]={"guidance":2,"seed":7}
        for i,(guidance,enhanced) in enumerate(((2,None),(7,None),(2,"Rewritten.")),2):
            r=copy.deepcopy(base); r["run_id"]=f"r{i}"
            r["generation_settings"].update(guidance=guidance,seed=i)
            r["auto_enhance_actual_prompt"]=enhanced
            d["runs"].append(r)
        groups=module.summarize(d)["groups"]
        self.assertEqual(sorted(g["generated"] for g in groups),[1,1,2])

    def test_contract_cannot_hide_checks_or_omit_required_inputs(self):
        d=fixture(); t=d["tests"][0]
        t["required_conditions"]={"objects":"hidden gate","event":"another hidden gate"}
        d["runs"][0]["checks"]={"objects":"pass","event":"pass"}
        with self.assertRaises(ValueError): module.validate(d)
        d=fixture(); c=d["tests"][0]["condition"]
        c["input_mode"]="motion_transfer"
        with self.assertRaises(ValueError): module.validate(d)
        c.update(input_mode="FLF2V",inputs=[{"file":"a.png","role":"first","slot":"start"}])
        with self.assertRaises(ValueError): module.validate(d)
        c["inputs"].append({"file":"a.png","role":"last","slot":"end"})
        module.validate(d)


if __name__ == "__main__":
    unittest.main()
