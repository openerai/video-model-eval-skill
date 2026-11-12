#!/usr/bin/env python3
"""Validate and summarize recorded manual video evaluations; never score media."""
import argparse
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

AXES = {"instruction", "temporal", "motion", "contact", "physics", "acting",
        "camera", "visual", "reference", "audio"}
STATES = {"generated", "unsupported", "unverified", "input_invalid",
          "execution_error", "timeout", "refused", "not_run"}
NA = {"unsupported", "unverified", "not_observed", "not_run", "input_invalid"}
VERDICTS = {"pass", "fail", "not_observed"}
MODES = {"T2V", "I2V", "R2V", "FLF2V", "extend", "V2V", "motion_transfer", "multishot", "audio"}
TRACKS = {"common", "optimized", "extension"}
CONDITION_KEYS = {"input_mode", "track", "duration_s", "aspect_ratio", "resolution",
                  "fps", "audio", "auto_enhance", "postprocess", "prompt_en", "inputs"}
ERRORS = {"ID", "BIND", "MOTION", "CONTACT", "PHYS", "SPACE", "CAMERA", "ORDER", "REF", "AUDIO"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def validate_condition(c, where):
    require(isinstance(c, dict) and set(c) == CONDITION_KEYS, f"{where}: condition keys must be {sorted(CONDITION_KEYS)}")
    require(c["input_mode"] in MODES and c["track"] in TRACKS, f"{where}: invalid mode/track")
    require(number(c["duration_s"]) and c["duration_s"] > 0, f"{where}: positive duration required")
    require(nonempty(c["aspect_ratio"]) and nonempty(c["prompt_en"]), f"{where}: ratio/prompt required")
    require(c["resolution"] is None or nonempty(c["resolution"]), f"{where}: resolution string/null required")
    require(c["fps"] is None or (number(c["fps"]) and c["fps"] > 0), f"{where}: fps positive/null required")
    require(c["audio"] is None or type(c["audio"]) is bool, f"{where}: audio bool/null required")
    require(c["auto_enhance"] in ("off", "on", "forced", "unknown"), f"{where}: auto_enhance invalid")
    require(nonempty(c["postprocess"]), f"{where}: postprocess required ('none' for original)")
    require(isinstance(c["inputs"], list), f"{where}: inputs list required")
    for item in c["inputs"]:
        require(isinstance(item, dict) and all(nonempty(item.get(k)) for k in ("file", "role", "slot")), f"{where}: input file/role/slot required")
        sha = item.get("sha256")
        require(sha is None or (isinstance(sha, str) and len(sha) == 64 and all(x in "0123456789abcdef" for x in sha)), f"{where}: invalid SHA-256")
    if c["input_mode"] in {"I2V", "R2V", "FLF2V"}:
        require(bool(c["inputs"]), f"{where}: this mode requires input records")


def validate(data):
    require(isinstance(data, dict) and type(data.get("schema_version")) is int and data["schema_version"] == 1, "schema_version must be integer 1")
    require(nonempty(data.get("protocol_id")), "protocol_id required")
    require(isinstance(data.get("tests"), list) and data["tests"], "tests must be nonempty")
    require(isinstance(data.get("runs"), list), "runs must be a list")
    tests = {}
    for t in data["tests"]:
        tid = t.get("test_id")
        require(nonempty(tid) and tid not in tests, "unique test_id required")
        require(nonempty(t.get("version")) and nonempty(t.get("condition_id")), f"{tid}: version/condition_id required")
        require(t.get("layer") in {"diagnostic", "production", "stress"}, f"{tid}: invalid layer")
        w = t.get("weights")
        require(isinstance(w, dict) and 1 <= len(w) <= 3 and set(w) <= AXES, f"{tid}: 1-3 recognized axes required")
        require(all(number(v) and v > 0 for v in w.values()), f"{tid}: positive finite weights required")
        require(t.get("primary_axis") in w, f"{tid}: primary_axis must be weighted")
        g = t.get("required_conditions")
        require(isinstance(g, dict) and 2 <= len(g) <= 4 and all(nonempty(k) and nonempty(v) for k,v in g.items()), f"{tid}: 2-4 gate IDs/descriptions required")
        require(type(t.get("planned_repeats")) is int and t["planned_repeats"] >= 1, f"{tid}: planned_repeats positive integer required")
        validate_condition(t.get("condition"), tid)
        tests[tid] = t
    seen = set()
    for r in data["runs"]:
        rid = r.get("run_id")
        require(nonempty(rid) and rid not in seen, "unique run_id required")
        seen.add(rid)
        tid = r.get("test_id")
        require(tid in tests, f"{rid}: unknown test_id")
        t = tests[tid]
        require(nonempty(r.get("model")) and nonempty(r.get("platform")) and nonempty(r.get("date")), f"{rid}: model/version, platform, date required")
        require(r.get("status") in STATES, f"{rid}: invalid status")
        if r.get("actual_condition") is not None:
            validate_condition(r["actual_condition"], rid)
        axes = r.get("axes", {})
        require(isinstance(axes, dict) and set(axes) <= set(t["weights"]), f"{rid}: unknown/unplanned axis")
        for axis, a in axes.items():
            require(isinstance(a, dict), f"{rid}/{axis}: score record required")
            score = a.get("score")
            if score is None:
                require(a.get("na_reason") in NA, f"{rid}/{axis}: explicit N/A reason required")
            else:
                require(type(score) is int and 0 <= score <= 4, f"{rid}/{axis}: score must be integer 0-4 (not bool)")
                require(nonempty(a.get("evidence")), f"{rid}/{axis}: observation evidence required")
                require(not a.get("na_reason"), f"{rid}/{axis}: scored axis cannot also be N/A")
        if r["status"] != "generated":
            require(not any(a.get("score") is not None for a in axes.values()), f"{rid}: non-generated run cannot have scores")
            require(not r.get("checks"), f"{rid}: non-generated run cannot have quality checks")
            continue
        require(isinstance(r.get("actual_condition"), dict), f"{rid}: generated run requires actual_condition")
        require(nonempty(r.get("video")), f"{rid}: video location required")
        require(r.get("review_status") in {"reviewed", "not_observed"}, f"{rid}: review_status required")
        observation = r.get("observation", {})
        method = observation.get("method")
        require(method in {"full_video", "partial_video", "frames", "none"}, f"{rid}: observation method required")
        require(nonempty(observation.get("evaluator")), f"{rid}: evaluator required")
        if r["review_status"] == "not_observed":
            require(not any(a.get("score") is not None for a in axes.values()) and not r.get("checks"), f"{rid}: unobserved run cannot contain scores/checks")
        else:
            require(method != "none", f"{rid}: reviewed run requires observation")
            require(set(axes) == set(t["weights"]), f"{rid}: every planned axis needs score or N/A")
            checks = r.get("checks")
            keys = {"objects", "event"} | set(t["required_conditions"])
            require(isinstance(checks, dict) and set(checks) == keys and set(checks.values()) <= VERDICTS, f"{rid}: basic/gate checks incomplete or invalid")
            if method == "frames":
                require(all(a.get("score") is None for k,a in axes.items() if k != "visual"), f"{rid}: frames-only observation permits visual scores only")
            ranges = observation.get("ranges_s", [])
            require(isinstance(ranges, list), f"{rid}: ranges_s must be a list")
            for pair in ranges:
                require(isinstance(pair, list) and len(pair) == 2 and all(number(x) for x in pair) and 0 <= pair[0] <= pair[1] <= r["actual_condition"]["duration_s"] + .1, f"{rid}: invalid observed range")
            if method == "full_video":
                end = 0.0
                for a,b in sorted(ranges):
                    require(a <= end + .02, f"{rid}: full_video ranges contain a gap")
                    end = max(end, b)
                require(end >= r["actual_condition"]["duration_s"] - .02, f"{rid}: full_video must cover actual duration")
        for error in r.get("errors", []):
            require(error.get("code") in ERRORS and nonempty(error.get("observation")), f"{rid}: invalid error code/evidence")
            start, end = error.get("start_s"), error.get("end_s")
            if start is None and end is None:
                require(nonempty(error.get("timecode_note")), f"{rid}: unknown timecode requires a reason")
            else:
                require(number(start) and number(end) and 0 <= start <= end <= r["actual_condition"]["duration_s"] + .1, f"{rid}: invalid error timecode")
    return tests


def core_verdict(r):
    if r["status"] != "generated" or r.get("review_status") != "reviewed":
        return "not_observed"
    vals = list(r["checks"].values())
    if "fail" in vals:
        return "fail"
    if "not_observed" in vals or r["observation"]["method"] != "full_video":
        return "not_observed"
    return "pass"


def stats(values):
    return {"n": len(values), "median": statistics.median(values) if values else None,
            "min": min(values) if values else None, "max": max(values) if values else None}


def summarize(data):
    tests = validate(data)
    groups = defaultdict(list)
    for r in data["runs"]:
        actual = r.get("actual_condition") or tests[r["test_id"]]["condition"]
        key = (r["test_id"], r["model"], r["platform"], digest(actual))
        groups[key].append(r)
    output = []
    for (tid, model, platform, condition_hash), runs in sorted(groups.items()):
        t = tests[tid]
        c = runs[0].get("actual_condition") or t["condition"]
        numeric = defaultdict(list)
        totals = defaultdict(list)
        run_details = []
        generated = [r for r in runs if r["status"] == "generated"]
        for r in runs:
            vals = {k:a["score"] for k,a in r.get("axes", {}).items() if a.get("score") is not None}
            for k,v in vals.items():
                numeric[k].append(v)
            signature = tuple(sorted(vals))
            score = None
            if vals:
                denom = sum(t["weights"][k] for k in vals)
                score = 100 * sum(t["weights"][k]*v for k,v in vals.items()) / (4 * denom)
                totals[signature].append(score)
            run_details.append({"run_id": r["run_id"], "core": core_verdict(r), "manual_score_100": score,
                                "scored_axes": list(signature), "axis_coverage": len(vals)/len(t["weights"])})
        core = Counter(core_verdict(r) for r in generated)
        denom = core["pass"] + core["fail"]
        warnings = []
        if condition_hash != digest(t["condition"]):
            warnings.append("actual_condition differs from planned condition; keep as separate condition")
        if any(c[k] is None for k in ("resolution", "fps", "audio")) or c["auto_enhance"] == "unknown" or any(i.get("sha256") is None for i in c["inputs"]):
            warnings.append("unverified settings/input hashes; strict comparability not established")
        if len(generated) < t["planned_repeats"]:
            warnings.append("generated repetitions below planned budget")
        if denom < 3:
            warnings.append("fewer than 3 core verdicts; exploratory evidence only")
        output.append({"test_id": tid, "version": t["version"], "condition_id": t["condition_id"],
                       "model": model, "platform": platform, "condition_sha256": condition_hash,
                       "input_mode": c["input_mode"], "track": c["track"], "records": len(runs),
                       "attempts": sum(r["status"] in {"generated", "execution_error", "timeout", "refused"} for r in runs),
                       "states": dict(Counter(r["status"] for r in runs)), "generated": len(generated),
                       "core_pass": core["pass"], "core_fail": core["fail"], "core_unobserved": core["not_observed"],
                       "core_denominator": denom, "core_success_rate": core["pass"]/denom if denom else None,
                       "axes": {k:{**stats(numeric[k]), "na_reasons": dict(Counter(
                           r.get("axes", {}).get(k, {}).get("na_reason", "not_observed")
                           for r in generated if r.get("axes", {}).get(k, {}).get("score") is None))}
                           for k in t["weights"]},
                       "manual_totals_by_scored_axes": [{"axes": list(k), "weights": {a:t["weights"][a] for a in k}, **stats(v)} for k,v in sorted(totals.items())],
                       "runs": run_details, "warnings": warnings})
    return {"schema_version": 1, "protocol_id": data["protocol_id"],
            "metric": "manual_observation_only", "formula": "100*sum(w*s)/(4*sum(w)), scored axes only",
            "no_runs_tests": sorted(set(tests)-{r["test_id"] for r in data["runs"]}), "groups": output}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--output", type=Path)
    ap.add_argument("--validate-only", action="store_true")
    args = ap.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        validate(data)
        result = {"valid": True, "tests": len(data["tests"]), "runs": len(data["runs"])} if args.validate_only else summarize(data)
        content = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            require(args.output.resolve() != args.input.resolve(), "output must not overwrite the source record")
            args.output.write_text(content, encoding="utf-8")
        else:
            print(content, end="")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        ap.exit(2, f"Invalid evaluation record: {exc}\n")


if __name__ == "__main__":
    main()
