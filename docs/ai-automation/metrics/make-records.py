#!/usr/bin/env python3
"""원본 측정값(raw/*.csv, *-env.json)을 plan.md 6.5 형식 JSON 기록으로 변환한다.

사용: python3 docs/ai-automation/metrics/make-records.py <BASELINE_DIR> [--seq 001] [--raw-dir DIR] [--scenario-version v1]
  예: python3 docs/ai-automation/metrics/make-records.py docs/ai-automation/metrics/baseline-v1.1.2
  예(워밍업 10회): ... make-records.py docs/ai-automation/metrics/baseline-v1.1.2 \
        --raw-dir docs/ai-automation/metrics/baseline-v1.1.2/raw-warmup10-run1 --scenario-version v2
- --raw-dir 기본값은 <BASELINE_DIR>/raw, --scenario-version 기본값은 v1(build.scenarios)이다.
  기본값으로 실행하면 기존 동작과 같다.

- <BASELINE_DIR>/raw/ 의 build-benchmark.csv, build-env.json, app-size.csv, app-size-env.json을 읽는다.
- --raw-dir에 quality-*.csv, quality-env.json이 있으면 코드 품질, 커버리지, 테스트도 기록한다.
- 기록은 <BASELINE_DIR>/<metric>.json 이 아니라 measurement_id 이름의 파일로 만든다.
  같은 파일이 이미 있으면 덮어쓰지 않고 중단한다(측정 기록은 추가만, plan.md 7.1).
- 4절 표에 넣을 요약을 출력한다.
"""
import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

VERSION = {"name": "1.1.2", "code": 5, "pr": None}
RUNNER_ID = "local-mac01"

BUILD_METRICS = {
    # gradle-profiler 시나리오 이름: (metric_id, scenario_id, 설명)
    # scenario_id 뒤에 --scenario-version(v1, v2 …)이 붙는다.
    "clean_build": ("build.clean", "build-clean", "매 반복 전 clean(측정 제외) 후 assembleDebug"),
    "incremental_non_abi": ("build.incremental.non_abi", "build-incremental-non-abi",
                            "apply-non-abi-change-to MemoryMainViewModel.kt 후 assembleDebug"),
    "incremental_abi": ("build.incremental.abi", "build-incremental-abi",
                        "apply-abi-change-to MemoryMainViewModel.kt 후 assembleDebug"),
    "no_op": ("build.noop", "build-noop", "변경 없이 assembleDebug"),
}
SCENARIO_TITLES = {
    "clean_build": "Clean build (clean -> assembleDebug)",
    "incremental_non_abi": "Incremental build (non-ABI change)",
    "incremental_abi": "Incremental build (ABI change)",
    "no_op": "No-op build",
}
SIZE_METRICS = {
    "apk": ("app.size.apk", "size-apk-v1", "./gradlew clean assembleRelease 결과 app-release-unsigned.apk"),
    "aab": ("app.size.aab", "size-aab-v1", "./gradlew clean bundleRelease 결과 app-release.aab"),
}

QUALITY_METRICS = [
    # (metric_id, scenario_id, 단위, 방향, 원본 CSV, 열)
    # scenario_id 뒤에 --scenario-version이 붙는다. v1은 도구 기본 설정, v2부터는 quality-standards.md 설정이다.
    ("code.static_analysis.issues", "quality-detekt", "count", "lower_is_better", "quality-detekt.csv", "issues"),
    ("code.complexity.cyclomatic", "quality-detekt", "count", "lower_is_better", "quality-detekt.csv", "cyclomatic_complexity"),
    ("test.coverage.line", "quality-kover", "percent", "higher_is_better", "quality-coverage.csv", "line_coverage_percent"),
    ("test.duration", "quality-tests", "ms", "lower_is_better", "quality-tests.csv", "duration_ms"),
    ("code.duplication.lines", "quality-cpd", "percent", "lower_is_better", "quality-duplication.csv", "duplicated_percent"),
]


def stats(values):
    return {
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "stddev": round(statistics.stdev(values), 2) if len(values) > 1 else 0.0,
        "stddev_kind": "sample",
    }


def read_build_csv(path):
    """gradle-profiler wide 형식 CSV에서 시나리오별 warm-up 수와 measured 값(ms)을 읽는다."""
    rows = list(csv.reader(open(path, encoding="utf-8")))
    header = next(r for r in rows if r and r[0] == "scenario")
    result = {name: {"warmups": 0, "values": []} for name in header[1:]}
    for r in rows:
        if not r:
            continue
        label = r[0].lower()
        for name, cell in zip(header[1:], r[1:]):
            if cell == "":
                continue
            if label.startswith("warm-up build"):
                result[name]["warmups"] += 1
            elif label.startswith("measured build"):
                result[name]["values"].append(float(cell))
    return result


def base_record(measured_at, date, metric_id, scenario_id, unit, env):
    return {
        "schema_version": 1,
        "measurement_id": f"{date}-{metric_id.replace('.', '-')}-{{seq}}",
        "metric_id": metric_id,
        "unit": unit,
        "direction": "lower_is_better",
        "status": "measured",
        "baseline_kind": "initial",
        "scenario_id": scenario_id,
        "runner_id": RUNNER_ID,
        "version": {**VERSION, "commit": env["commit"]},
        "environment": {
            "device": f"{env['machine_model']} ({env['cpu']}, {env['memory_gb']}GB)",
            "os": env["os"],
            "build_type": None,
            "test_data": None,
        },
        "conditions": {},
        "raw_values": [],
        "stats": {},
        "comparison": {"vs_previous": None, "vs_initial": None, "vs_target": None},
        "change": {"files": [], "feature": "", "purpose": "0단계 최초 기준선"},
        "measured_at": measured_at,
    }


def build_records(raw_dir, scenario_version):
    env = json.load(open(raw_dir / "build-env.json"))
    data = read_build_csv(raw_dir / "build-benchmark.csv")
    date = env["started_at"][:10]
    out = []
    for name, (metric_id, scenario_id, desc) in BUILD_METRICS.items():
        # CSV 열 머리글은 시나리오 이름이 아니라 build.scenarios의 title이다.
        d = data[SCENARIO_TITLES[name]]
        rec = base_record(env["finished_at"], date, metric_id, f"{scenario_id}-{scenario_version}", "ms", env)
        rec["environment"]["build_type"] = "debug"
        rec["conditions"] = {
            "tool": f"gradle-profiler --benchmark, {env.get('scenario_file', 'build.scenarios')}:{name} ({desc})",
            "tool_version": f"{env['gradle_profiler_version']}; Gradle {env['gradle_version']}; JDK {env['jdk']}",
            "warmup": d["warmups"],
            "iterations": len(d["values"]),
            "cache_state": "warm daemon(gradle-profiler가 반복 간 재사용), 별도 Gradle user home",
            "build_cache": env["org.gradle.caching"],
            "configuration_cache": env["org.gradle.configuration-cache"],
            "parallel": env["org.gradle.parallel"],
            "gradle_jvmargs": env["org.gradle.jvmargs"],
            "checkout": "기준 커밋의 별도 git worktree",
        }
        # 전원·발열 기록은 해당 항목을 남긴 측정에만 넣는다(기존 기록과 형식 호환).
        for key in ("power_before", "thermal_before", "power_after", "thermal_after"):
            if key in env:
                rec["conditions"][key] = env[key]
        rec["raw_values"] = d["values"]
        rec["stats"] = stats(d["values"])
        out.append(rec)
    return out


def size_records(raw_dir):
    env = json.load(open(raw_dir / "app-size-env.json"))
    rows = list(csv.DictReader(open(raw_dir / "app-size.csv", encoding="utf-8")))
    date = env["started_at"][:10]
    out = []
    for kind, (metric_id, scenario_id, desc) in SIZE_METRICS.items():
        rs = [r for r in rows if r["artifact"] == kind]
        values = [int(r["bytes"]) for r in rs]
        hashes = sorted({r["sha256"] for r in rs})
        rec = base_record(env["finished_at"], date, metric_id, scenario_id, "bytes", env)
        rec["environment"]["build_type"] = "release"
        rec["conditions"] = {
            "tool": f"{desc}, stat -f %z",
            "tool_version": f"JDK {env['jdk']}",
            "warmup": 0,
            "iterations": len(values),
            "cache_state": "매 반복 clean 후 빌드, 빌드 캐시 미사용(프로젝트 설정)",
            "signing": "서명 전(저장소에 서명 설정 없음). Play 스토어에서 사용자가 받는 크기와 다름",
            "sha256": hashes,
            "deterministic": len(hashes) == 1,
            "checkout": "기준 커밋의 별도 git worktree",
        }
        rec["raw_values"] = values
        rec["stats"] = stats(values)
        out.append(rec)
    return out


def quality_records(raw_dir, scenario_version):
    env = json.load(open(raw_dir / "quality-env.json"))
    date = env["started_at"][:10]
    out = []
    settings = "기본 설정" if scenario_version == "v1" else "quality-standards.md 설정"
    for metric_id, scenario_id, unit, direction, name, column in QUALITY_METRICS:
        # 테스트와 중복률 CSV는 2026-12-29 이후 측정에만 있다.
        if not (raw_dir / name).exists():
            continue
        rows = list(csv.DictReader(open(raw_dir / name, encoding="utf-8")))
        # Detekt는 모듈별 행과 합계(TOTAL) 행이 있다. 합계를 기록하고 모듈별 값은 원본 CSV에 둔다.
        rows = [r for r in rows if r.get("module", "TOTAL") == "TOTAL"]
        values = [float(r[column]) if unit == "percent" else int(r[column]) for r in rows]
        rec = base_record(env["finished_at"], date, metric_id, f"{scenario_id}-{scenario_version}", unit, env)
        rec["direction"] = direction
        rec["conditions"] = {
            "tool": "measure-quality.sh: ./gradlew clean detekt --continue, ./gradlew :koverXmlReport :koverLog",
            "tool_version": f"도구 설정 {env['tools_commit'][:7]}(Detekt 1.23.8, Kover 0.9.11, {settings}); JDK {env['jdk']}",
            "warmup": 0,
            "iterations": len(values),
            "cache_state": "매 반복 clean 후 실행, 빌드 캐시 미사용(프로젝트 설정)",
            "deterministic": len(set(values)) == 1,
            "checkout": "기준 커밋의 별도 git worktree에 도구 설정만 적용",
            "raw": f"{raw_dir.name}/{name}",
        }
        if metric_id == "test.coverage.line":
            rec["conditions"]["lines"] = {"missed": int(rows[0]["line_missed"]), "covered": int(rows[0]["line_covered"])}
            rec["conditions"]["scope"] = "11개 모듈 합계, debug·release 단위 테스트, 생성 코드(Hilt, databinding, Room 등) " + (
                "포함" if scenario_version == "v1" else "와 미리보기 함수 제외")
        elif metric_id == "test.duration":
            rec["conditions"]["tests"] = {k: int(rows[0][k]) for k in ("tests", "failures", "errors", "skipped")}
            rec["conditions"]["scope"] = "testDebugUnitTest와 :core:model:test의 테스트 실행 시간 합계(컴파일 제외)"
        elif metric_id == "code.duplication.lines":
            rec["conditions"]["tool"] = f"measure-quality.sh: pmd cpd --minimum-tokens {env['cpd_minimum_tokens']} --language kotlin"
            rec["conditions"]["tool_version"] = f"PMD {env['pmd_version']}; JDK {env['jdk']}"
            rec["conditions"]["lines"] = {"duplicated": int(rows[0]["duplicated_lines"]), "total": int(rows[0]["total_lines"])}
            rec["conditions"]["duplications"] = int(rows[0]["duplications"])
        rec["raw_values"] = values
        rec["stats"] = stats(values)
        rec["change"]["purpose"] = (
            "최초 기준선(1단계 3번 작업에서 측정)" if scenario_version == "v1"
            else "최초 기준선 커밋을 품질 기준 설정으로 다시 측정(1단계 4번 작업)")
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("baseline_dir", type=Path)
    ap.add_argument("--seq", default="001")
    ap.add_argument("--raw-dir", type=Path, default=None)
    ap.add_argument("--scenario-version", default="v1")
    args = ap.parse_args()
    raw = args.raw_dir if args.raw_dir else args.baseline_dir / "raw"

    records = []
    if (raw / "build-benchmark.csv").exists():
        records += build_records(raw, args.scenario_version)
    if (raw / "app-size.csv").exists():
        records += size_records(raw)
    if (raw / "quality-detekt.csv").exists():
        records += quality_records(raw, args.scenario_version)
    if not records:
        sys.exit(f"원본 측정값이 없습니다: {raw}")

    for rec in records:
        rec["measurement_id"] = rec["measurement_id"].format(seq=args.seq)
        assert rec["conditions"]["iterations"] == len(rec["raw_values"])
        path = args.baseline_dir / f"{rec['measurement_id']}.json"
        if path.exists():
            sys.exit(f"이미 있는 기록은 덮어쓰지 않습니다: {path} (--seq를 올리세요)")
    for rec in records:
        path = args.baseline_dir / f"{rec['measurement_id']}.json"
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        s = rec["stats"]
        if rec["unit"] == "ms":
            conv, unit = 1000, "s"
        elif rec["unit"] in ("count", "percent"):
            conv, unit = 1, " " + rec["unit"]
        else:
            conv, unit = 1_000_000, "MB"
        print(f"{rec['metric_id']:28} median={s['median']/conv:.3f}{unit} mean={s['mean']/conv:.3f}{unit} "
              f"sd={s['stddev']/conv:.3f}{unit} n={len(rec['raw_values'])} -> {path.name}")


if __name__ == "__main__":
    main()
