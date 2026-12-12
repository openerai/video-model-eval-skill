#!/usr/bin/env python3
"""Validate and summarize recorded manual video evaluations; never score media.

Aggregates human verdicts per (test, model, platform, actual condition): core gate
outcomes, axis score distributions, adoption decisions (keeper rate, usable seconds),
cost per usable second and generation latency. Optional Markdown report in Korean.
"""
import argparse
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

AXES = {"instruction", "temporal", "motion", "contact", "physics", "acting",
        "camera", "visual", "reference", "audio", "text", "sync", "continuity"}
EDIT_AXES = {"edit_fidelity", "source_preservation"}
EDIT_MODES = {"V2V", "extend", "motion_transfer"}
AUDIO_AXES = {"audio", "sync"}
STATES = {"generated", "unsupported", "unverified", "input_invalid",
          "execution_error", "timeout", "refused", "not_run"}
SUBMITTED = {"generated", "execution_error", "timeout", "refused"}
NA = {"unsupported", "unverified", "not_observed", "not_run", "input_invalid"}
VERDICTS = {"pass", "fail", "not_observed"}
MODES = {"T2V", "I2V", "R2V", "FLF2V", "extend", "V2V", "motion_transfer", "multishot", "audio"}
TRACKS = {"common", "optimized", "extension"}
CONDITION_KEYS = {"input_mode", "track", "duration_s", "aspect_ratio", "resolution",
                  "fps", "audio", "auto_enhance", "postprocess", "prompt_en", "inputs"}
ERRORS = {"ID", "BIND", "MOTION", "CONTACT", "PHYS", "SPACE", "CAMERA", "ORDER", "REF", "AUDIO",
          "MORPH", "TEXT", "CROWD", "EDIT", "JOIN", "CUT", "TIMING", "ART", "NEG"}
DECISIONS = {"keep", "trim", "fix", "reject"}
KEEP = {"keep", "trim"}
DELIVERY_IDS = {f"D{i}" for i in range(1, 8)}
DELIVERY_VERDICTS = {"pass", "fail", "not_checked"}

WARNING_KO = {
    "actual_condition differs": "실제 조건이 계획과 달라 별도 조건으로 집계함",
    "unverified settings": "해상도·FPS·오디오·보강·입력 해시 중 미확인 항목이 있어 엄밀 비교 불가",
    "generated repetitions below": "생성 반복이 계획보다 적음",
    "fewer than 3 core verdicts": "핵심 판정이 3개 미만이라 탐색 근거로만 사용",
    "adoption decisions incomplete": "채택 결정이 없는 생성 영상이 있어 채택률을 계산하지 않음",
    "cost records incomplete": "비용 기록이 빠진 제출 시도가 있어 총비용을 계산하지 않음",
    "cost units differ": "비용 단위가 섞여 있어 합산하지 않음",
    "kept despite core fail": "핵심 조건 실패이지만 채택된 시도가 있음(용도 전환 여부 확인)",
    "kept despite delivery fail": "납품 게이트(D1~D7) 실패인데 채택된 시도가 있음(보정 계획 확인)",
    "limited observations": "일부 구간 또는 프레임만 확인한 점수는 전체 영상 통계에서 제외함",
    "audio review unconfirmed": "청취 여부를 확인할 수 없어 해당 음성·동기 점수를 집계에서 제외함",
    "primary axis unobserved": "핵심 축이 미관찰인 시도에서 통과 판정과 총점을 보류함",
}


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
    if c["input_mode"] in {"I2V", "R2V", "FLF2V", "V2V", "extend", "motion_transfer"}:
        require(bool(c["inputs"]), f"{where}: this mode requires input records")
    if c["input_mode"] == "FLF2V":
        require(len({i["slot"] for i in c["inputs"]}) >= 2, f"{where}: first and last frames require distinct slots")


def validate_ranges(ranges, duration, where, label):
    require(isinstance(ranges, list), f"{where}: {label} must be a list")
    for pair in ranges:
        require(isinstance(pair, list) and len(pair) == 2 and all(number(x) for x in pair)
                and 0 <= pair[0] <= pair[1] <= duration + .1, f"{where}: invalid {label}")


def validate_resources(r, rid):
    cost = r.get("cost")
    if cost is not None:
        require(isinstance(cost, dict), f"{rid}: cost must be an object")
        value, unit = cost.get("value"), cost.get("unit")
        require(value is None or (number(value) and value >= 0), f"{rid}: cost value must be non-negative or null")
        require(unit is None or nonempty(unit), f"{rid}: cost unit must be text or null")
        require(value is None or unit is not None, f"{rid}: cost value requires a unit")
    for key in ("generation_seconds", "queue_seconds"):
        value = r.get(key)
        require(value is None or (number(value) and value >= 0), f"{rid}: {key} must be non-negative or null")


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
        validate_condition(t.get("condition"), tid)
        allowed = AXES | (EDIT_AXES if t["condition"]["input_mode"] in EDIT_MODES else set())
        w = t.get("weights")
        require(isinstance(w, dict) and 1 <= len(w) <= 3 and set(w) <= allowed,
                f"{tid}: 1-3 recognized axes required (edit axes only for {sorted(EDIT_MODES)})")
        require(all(number(v) and v > 0 for v in w.values()), f"{tid}: positive finite weights required")
        require(t.get("primary_axis") in w, f"{tid}: primary_axis must be weighted")
        g = t.get("required_conditions")
        require(isinstance(g, dict) and 2 <= len(g) <= 4 and all(nonempty(k) and nonempty(v) for k,v in g.items()), f"{tid}: 2-4 gate IDs/descriptions required")
        require(not {"objects", "event"}.intersection(g), f"{tid}: objects and event are reserved for basic checks")
        require(type(t.get("planned_repeats")) is int and t["planned_repeats"] >= 1, f"{tid}: planned_repeats positive integer required")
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
        validate_resources(r, rid)
        require(isinstance(r.get("generation_settings", {}), dict), f"{rid}: generation_settings must be an object")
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
        production = r.get("production")
        require(production is None or isinstance(production, dict), f"{rid}: production must be an object")
        decision = (production or {}).get("decision")
        require(decision is None or decision in DECISIONS, f"{rid}: decision must be keep/trim/fix/reject or null")
        for key in ("review_minutes", "fix_minutes"):
            value = (production or {}).get(key)
            require(value is None or (number(value) and value >= 0), f"{rid}: production.{key} must be non-negative or null")
        delivery = r.get("delivery_checks")
        require(delivery is None or (isinstance(delivery, dict) and set(delivery) <= DELIVERY_IDS
                and set(delivery.values()) <= DELIVERY_VERDICTS), f"{rid}: delivery_checks must map D1-D7 to pass/fail/not_checked")
        if r["status"] != "generated":
            require(not any(a.get("score") is not None for a in axes.values()), f"{rid}: non-generated run cannot have scores")
            require(not r.get("checks"), f"{rid}: non-generated run cannot have quality checks")
            require(decision is None and not (production or {}).get("usable_ranges_s"), f"{rid}: non-generated run cannot have an adoption decision")
            require(not delivery, f"{rid}: non-generated run cannot have delivery checks")
            continue
        require(isinstance(r.get("actual_condition"), dict), f"{rid}: generated run requires actual_condition")
        require(nonempty(r.get("video")), f"{rid}: video location required")
        require(r.get("review_status") in {"reviewed", "not_observed"}, f"{rid}: review_status required")
        duration = r["actual_condition"]["duration_s"]
        observation = r.get("observation", {})
        method = observation.get("method")
        require(method in {"full_video", "partial_video", "frames", "none"}, f"{rid}: observation method required")
        require(nonempty(observation.get("evaluator")), f"{rid}: evaluator required")
        listened = observation.get("audio_reviewed")
        require(listened is None or type(listened) is bool, f"{rid}: audio_reviewed must be bool/null")
        if listened is False:
            require(not any(axes.get(k, {}).get("score") is not None for k in AUDIO_AXES),
                    f"{rid}: audio/sync ratings require listening")
        if decision is not None:
            require(method == "full_video", f"{rid}: production decisions require full playback")
        if r["review_status"] == "not_observed":
            require(not any(a.get("score") is not None for a in axes.values()) and not r.get("checks"), f"{rid}: unobserved run cannot contain scores/checks")
            require(decision is None, f"{rid}: adoption decision requires a reviewed run")
        else:
            require(method != "none", f"{rid}: reviewed run requires observation")
            require(set(axes) == set(t["weights"]), f"{rid}: every planned axis needs score or N/A")
            checks = r.get("checks")
            keys = {"objects", "event"} | set(t["required_conditions"])
            require(isinstance(checks, dict) and set(checks) == keys and set(checks.values()) <= VERDICTS, f"{rid}: basic/gate checks incomplete or invalid")
            if method == "frames":
                require(all(a.get("score") is None for k,a in axes.items() if k != "visual"), f"{rid}: frames-only observation permits visual scores only")
            ranges = observation.get("ranges_s", [])
            validate_ranges(ranges, duration, rid, "observed range")
            require(bool(ranges), f"{rid}: record observed intervals or sampled frame times")
            if method != "frames":
                require(all(a < b for a,b in ranges), f"{rid}: playback requires positive observed intervals")
            if method == "full_video":
                end = 0.0
                for a,b in sorted(ranges):
                    require(a <= end + .02, f"{rid}: full_video ranges contain a gap")
                    end = max(end, b)
                require(end >= duration - .02, f"{rid}: full_video must cover actual duration")
        if production is not None:
            usable = production.get("usable_ranges_s", [])
            validate_ranges(usable, duration, rid, "usable range")
            require(all(a < b <= duration for a,b in usable), f"{rid}: usable ranges must have positive length inside the clip")
            require(not usable or decision is not None, f"{rid}: usable ranges require a production decision")
            if decision in KEEP:
                require(bool(usable), f"{rid}: keep/trim requires usable_ranges_s")
            if decision == "reject":
                require(not usable, f"{rid}: rejected run cannot have usable ranges")
        for error in r.get("errors", []):
            require(error.get("code") in ERRORS and nonempty(error.get("observation")), f"{rid}: invalid error code/evidence")
            start, end = error.get("start_s"), error.get("end_s")
            if start is None and end is None:
                require(nonempty(error.get("timecode_note")), f"{rid}: unknown timecode requires a reason")
            else:
                require(number(start) and number(end) and 0 <= start <= end <= duration + .1, f"{rid}: invalid error timecode")
    return tests


def observed_scores(r):
    # Older schema-1 logs may contain audio scores but no confirmation of listening.
    listened = (r.get("observation") or {}).get("audio_reviewed") is True
    return {k: a["score"] for k, a in r.get("axes", {}).items()
            if a.get("score") is not None and (k not in AUDIO_AXES or listened)}


def core_verdict(r, primary_axis=None):
    if r["status"] != "generated" or r.get("review_status") != "reviewed":
        return "not_observed"
    vals = list(r["checks"].values())
    if "fail" in vals:
        return "fail"
    if "not_observed" in vals or r["observation"]["method"] != "full_video":
        return "not_observed"
    if primary_axis is not None and primary_axis not in observed_scores(r):
        return "not_observed"
    return "pass"


def stats(values):
    return {"n": len(values), "median": statistics.median(values) if values else None,
            "min": min(values) if values else None, "max": max(values) if values else None}


def merged_length(ranges):
    total, end = 0.0, None
    for a, b in sorted(ranges):
        if end is None or a > end:
            total += b - a
            end = b
        elif b > end:
            total += b - end
            end = b
    return total


def nearest_rank(values, q):
    v = sorted(values)
    return v[max(0, math.ceil(q * len(v)) - 1)] if v else None


def production_summary(runs, warnings):
    submitted = [r for r in runs if r["status"] in SUBMITTED]
    generated = [r for r in runs if r["status"] == "generated"]
    decisions = Counter((r.get("production") or {}).get("decision") for r in generated)
    undecided = decisions.pop(None, 0)
    kept = [r for r in generated if (r.get("production") or {}).get("decision") in KEEP]
    usable = sum(merged_length(r["production"]["usable_ranges_s"]) for r in kept)
    despite = sum(core_verdict(r) == "fail" for r in kept)
    keeper_rate = None
    if submitted and not undecided:
        keeper_rate = len(kept) / len(submitted)
    elif undecided and decisions:
        warnings.append(f"adoption decisions incomplete: {undecided} generated run(s) without decision")
    if despite:
        warnings.append(f"kept despite core fail: {despite}")
    costs = [(r.get("cost") or {}) for r in submitted]
    missing = sum(c.get("value") is None for c in costs)
    units = {c.get("unit") for c in costs if c.get("value") is not None}
    total, unit, cost_note = None, None, None
    if submitted and not missing and len(units) == 1:
        total, unit = sum(c["value"] for c in costs), units.pop()
    elif missing and len(units) > 0:
        cost_note = "incomplete"
        warnings.append(f"cost records incomplete: {missing} of {len(submitted)} submitted attempt(s)")
    elif len(units) > 1:
        cost_note = "mixed_units"
        warnings.append(f"cost units differ: {sorted(units)}")
    per_second = None
    if total is not None and keeper_rate is not None:
        per_second = total / usable if usable > 0 else None
        if usable == 0:
            cost_note = "no_usable_seconds"
    latency = [r["generation_seconds"] for r in submitted if number(r.get("generation_seconds"))]
    delivery_fail = Counter(k for r in generated for k, v in (r.get("delivery_checks") or {}).items() if v == "fail")
    failed_runs = [r for r in generated if "fail" in (r.get("delivery_checks") or {}).values()]
    kept_delivery_fail = sum(r in failed_runs for r in kept)
    if kept_delivery_fail:
        warnings.append(f"kept despite delivery fail: {kept_delivery_fail}")
    labor_runs = [r for r in generated if any(number((r.get("production") or {}).get(k)) for k in ("review_minutes", "fix_minutes"))]
    labor = sum(sum((r["production"].get(k) or 0) for k in ("review_minutes", "fix_minutes")) for r in labor_runs)
    labor_per_second = labor / usable if labor_runs and keeper_rate is not None and usable > 0 else None
    return {"submitted_attempts": len(submitted), "decisions": dict(decisions), "undecided_generated": undecided,
            "keeper_count": len(kept), "keeper_rate": keeper_rate, "fix_count": decisions.get("fix", 0),
            "kept_despite_core_fail": despite, "usable_seconds": round(usable, 3),
            "cost_total": total, "cost_unit": unit, "cost_note": cost_note,
            "cost_per_usable_second": per_second,
            "generation_seconds": {"n": len(latency), "p50": statistics.median(latency) if latency else None,
                                   "p90_nearest_rank": nearest_rank(latency, .9)},
            "delivery": {"checked_runs": sum(any(v != "not_checked" for v in (r.get("delivery_checks") or {}).values()) for r in generated),
                         "failed_runs": len(failed_runs), "fail_counts": dict(sorted(delivery_fail.items())),
                         "kept_despite_delivery_fail": kept_delivery_fail},
            "labor_minutes": {"runs_recorded": len(labor_runs), "total": round(labor, 2) if labor_runs else None,
                              "per_usable_second": labor_per_second}}


def condition_digest(actual, run):
    """Separate differing controls, retaining schema-1 hashes for plain repeats."""
    controls = {k: v for k, v in run.get("generation_settings", {}).items() if k != "seed"}
    enhanced = run.get("auto_enhance_actual_prompt")
    if nonempty(enhanced) and enhanced != actual["prompt_en"]:
        actual = {**actual, "auto_enhance_actual_prompt": enhanced}
    return digest({**actual, "generation_settings": controls} if controls else actual)


def summarize(data):
    tests = validate(data)
    groups = defaultdict(list)
    for r in data["runs"]:
        actual = r.get("actual_condition") or tests[r["test_id"]]["condition"]
        key = (r["test_id"], r["model"], r["platform"], condition_digest(actual, r))
        groups[key].append(r)
    output = []
    for (tid, model, platform, condition_hash), runs in sorted(groups.items()):
        t = tests[tid]
        c = runs[0].get("actual_condition") or t["condition"]
        numeric = defaultdict(list)
        missing = defaultdict(Counter)
        totals = defaultdict(list)
        run_details = []
        generated = [r for r in runs if r["status"] == "generated"]
        for r in runs:
            vals = observed_scores(r)
            method = (r.get("observation") or {}).get("method", "none")
            limited = method in {"frames", "partial_video"}
            if r["status"] == "generated":
                for k in t["weights"]:
                    if k not in vals:
                        reason = r.get("axes", {}).get(k, {}).get("na_reason") or "not_observed"
                        missing[k][reason] += 1
                    elif limited:
                        missing[k][method] += 1
                    else:
                        numeric[k].append(vals[k])
            signature = tuple(sorted(vals))
            score = None
            if method == "full_video" and t["primary_axis"] in vals:
                denom = sum(t["weights"][k] for k in vals)
                score = 100 * sum(t["weights"][k]*v for k,v in vals.items()) / (4 * denom)
                totals[signature].append(score)
            run_details.append({"run_id": r["run_id"], "core": core_verdict(r, t["primary_axis"]), "manual_score_100": score,
                                "observation_method": method, "limited_scores": vals if limited else {},
                                "scored_axes": list(signature), "axis_coverage": len(vals)/len(t["weights"]),
                                "decision": (r.get("production") or {}).get("decision")})
        core = Counter(core_verdict(r, t["primary_axis"]) for r in generated)
        denom = core["pass"] + core["fail"]
        warnings = []
        if any(d["limited_scores"] for d in run_details):
            warnings.append("limited observations: frame/partial scores excluded from full-video statistics")
        if any(r["observation"].get("audio_reviewed") is not True and
               any(r.get("axes", {}).get(k, {}).get("score") is not None for k in AUDIO_AXES) for r in generated):
            warnings.append("audio review unconfirmed: excluded audio/sync ratings")
        if any(r["review_status"] == "reviewed" and r["observation"]["method"] == "full_video"
               and t["primary_axis"] not in observed_scores(r) for r in generated):
            warnings.append("primary axis unobserved: withheld passes and totals")
        if digest(c) != digest(t["condition"]):
            warnings.append("actual_condition differs from planned condition; keep as separate condition")
        if any(c[k] is None for k in ("resolution", "fps", "audio")) or c["auto_enhance"] == "unknown" or any(i.get("sha256") is None for i in c["inputs"]):
            warnings.append("unverified settings/input hashes; strict comparability not established")
        if len(generated) < t["planned_repeats"]:
            warnings.append("generated repetitions below planned budget")
        if denom < 3:
            warnings.append("fewer than 3 core verdicts; exploratory evidence only")
        production = production_summary(runs, warnings)
        output.append({"test_id": tid, "version": t["version"], "condition_id": t["condition_id"],
                       "model": model, "platform": platform, "condition_sha256": condition_hash,
                       "input_mode": c["input_mode"], "track": c["track"], "records": len(runs),
                       "attempts": sum(r["status"] in SUBMITTED for r in runs),
                       "states": dict(Counter(r["status"] for r in runs)), "generated": len(generated),
                       "core_pass": core["pass"], "core_fail": core["fail"], "core_unobserved": core["not_observed"],
                       "core_denominator": denom, "core_success_rate": core["pass"]/denom if denom else None,
                       "axes": {k:{**stats(numeric[k]), "na_reasons": dict(missing[k])}
                           for k in t["weights"]},
                       "manual_totals_by_scored_axes": [{"axes": list(k), "weights": {a:t["weights"][a] for a in k}, **stats(v)} for k,v in sorted(totals.items())],
                       "production": production, "runs": run_details, "warnings": warnings})
    comparisons = []
    by_condition = defaultdict(list)
    for g in output:
        by_condition[(g["test_id"], g["condition_sha256"])].append(g)
    for (tid, h), members in sorted(by_condition.items()):
        if len({g["model"] for g in members}) < 2:
            continue
        comparisons.append({"test_id": tid, "condition_sha256": h,
                            "equal_generated_counts": len({g["generated"] for g in members}) == 1,
                            "models": [{"model": g["model"], "platform": g["platform"], "generated": g["generated"],
                                        "core_pass": g["core_pass"], "core_denominator": g["core_denominator"],
                                        "keeper_rate": g["production"]["keeper_rate"],
                                        "cost_per_usable_second": g["production"]["cost_per_usable_second"],
                                        "cost_unit": g["production"]["cost_unit"]} for g in sorted(members, key=lambda x: (x["model"], x["platform"]))],
                            "note": "Same test and identical actual condition; listed alphabetically, no ranking implied."})
    return {"schema_version": 1, "protocol_id": data["protocol_id"],
            "metric": "manual_observation_only", "formula": "100*sum(w*s)/(4*sum(w)), scored axes only",
            "keeper_rate_definition": "(keep+trim) / submitted attempts (generated+error+timeout+refused); null until every generated run has a decision",
            "no_runs_tests": sorted(set(tests)-{r["test_id"] for r in data["runs"]}),
            "groups": output, "comparisons": comparisons}


def fmt(value, digits=2, pct=False):
    if value is None:
        return "—"
    if pct:
        return f"{100*value:.0f}%"
    return f"{float(value):.{digits}f}" if number(value) else str(value)


def warning_ko(text):
    return next((ko for en, ko in WARNING_KO.items() if text.startswith(en)), text)


def markdown(summary):
    lines = [f"# 수동 관찰 집계 · {summary['protocol_id']}", "",
             "> 사람이 기록한 판정만 집계했다. 동영상 자동 채점이나 공식 벤치마크 점수가 아니며 순위를 만들지 않는다.", "",
             "## 테스트별 결과", "",
             "| 테스트 | 모델 · 플랫폼 | 모드/트랙 | 제출 → 생성 | 핵심 통과 | 미관찰 | 채택률 (keep+trim/제출) | 채택 초 | 초당 비용 | 초당 판정·후반 분 | 납품 게이트 실패 | 생성 시간 p50/p90 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in summary["groups"]:
        p = g["production"]
        cost = "—" if p["cost_per_usable_second"] is None else f"{p['cost_per_usable_second']:.3f} {p['cost_unit']}"
        gen = p["generation_seconds"]
        lines.append(f"| {g['test_id']} ({g['condition_id']} · `{g['condition_sha256'][:12]}`) | {g['model']} · {g['platform']} | {g['input_mode']}/{g['track']} | "
                     f"{g['attempts']} → {g['generated']} | {g['core_pass']}/{g['core_denominator']} | {g['core_unobserved']} | "
                     f"{fmt(p['keeper_rate'], pct=True)} ({p['keeper_count']}/{p['submitted_attempts']}) | {p['usable_seconds']} | {cost} | "
                     f"{fmt(p['labor_minutes']['per_usable_second'])} | {p['delivery']['failed_runs']}/{p['delivery']['checked_runs']} | "
                     f"{fmt(gen['p50'], 1)} / {fmt(gen['p90_nearest_rank'], 1)} (n={gen['n']}) |")
    lines += ["", "## 축별 점수", "", "전체 재생 기준 중앙값 [최소–최대] (n). 부분 재생·표본 프레임과 미관찰은 사유별로 따로 센다.", ""]
    for g in summary["groups"]:
        cells = []
        for axis, s in g["axes"].items():
            na = ", ".join(f"{k} {v}" for k, v in s["na_reasons"].items())
            val = "—" if not s["n"] else f"{fmt(s['median'], 1)} [{s['min']}–{s['max']}] (n={s['n']})"
            cells.append(f"{axis}: {val}" + (f" · N/A {na}" if na else ""))
        lines.append(f"- **{g['test_id']} · {g['model']}** `{g['condition_sha256'][:12]}` — " + " / ".join(cells))
    warned = [(g, w) for g in summary["groups"] for w in g["warnings"]]
    if warned:
        lines += ["", "## 해석 주의", ""]
        lines += [f"- {g['test_id']} · {g['model']}: {warning_ko(w)}" for g, w in warned]
    if summary["comparisons"]:
        lines += ["", "## 같은 조건의 모델 나란히 보기", "", "같은 테스트·같은 실제 조건만 묶었다. 이름순이며 우열을 뜻하지 않는다.", ""]
        for c in summary["comparisons"]:
            note = "" if c["equal_generated_counts"] else " (생성 수가 달라 직접 비교 주의)"
            lines.append(f"**{c['test_id']}** `{c['condition_sha256'][:12]}`{note}")
            lines += ["", "| 모델 · 플랫폼 | 생성 | 핵심 통과 | 채택률 | 초당 비용 |", "|---|---|---|---|---|"]
            for m in c["models"]:
                cost = "—" if m["cost_per_usable_second"] is None else f"{m['cost_per_usable_second']:.3f} {m['cost_unit']}"
                lines.append(f"| {m['model']} · {m['platform']} | {m['generated']} | {m['core_pass']}/{m['core_denominator']} | {fmt(m['keeper_rate'], pct=True)} | {cost} |")
            lines.append("")
    if summary["no_runs_tests"]:
        lines += ["", "## 실행 기록이 없는 테스트", "", ", ".join(summary["no_runs_tests"])]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--output", type=Path)
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--format", choices=("json", "md"), default="json", help="md writes a Korean Markdown report")
    args = ap.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        validate(data)
        if args.validate_only:
            content = json.dumps({"valid": True, "tests": len(data["tests"]), "runs": len(data["runs"])}, ensure_ascii=False, indent=2) + "\n"
        else:
            result = summarize(data)
            content = markdown(result) if args.format == "md" else json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            require(args.output.resolve() != args.input.resolve(), "output must not overwrite the source record")
            args.output.write_text(content, encoding="utf-8")
        else:
            print(content, end="")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        ap.exit(2, f"Invalid evaluation record: {exc}\n")


if __name__ == "__main__":
    main()
