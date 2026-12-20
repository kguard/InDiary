#!/usr/bin/env bash
# 빌드 시간 측정 (00-baseline.md 3.1)
#
# 기준 커밋 worktree에서 build.scenarios의 4개 시나리오를 gradle-profiler로 측정하고,
# 원본 CSV와 측정 환경을 OUT_DIR에 저장한다. JSON 기록은 make-records.py가 만든다.
#
# 사용: docs/ai-automation/metrics/measure-build-time.sh <OUT_DIR> [SCENARIO_FILE]
#   SCENARIO_FILE을 생략하면 build.scenarios(워밍업 2회)를 쓴다.
#   예: docs/ai-automation/metrics/measure-build-time.sh docs/ai-automation/metrics/baseline-v1.1.2/raw
#   예: docs/ai-automation/metrics/measure-build-time.sh docs/ai-automation/metrics/baseline-v1.1.2/raw-warmup10-run1 docs/ai-automation/metrics/build-warmup10.scenarios
# OUT_DIR에 이미 결과가 있으면 덮어쓰지 않고 중단한다(측정 기록은 추가만, plan.md 7.1).

source "$(dirname "$0")/common.sh"

OUT_DIR="${1:?결과 저장 경로를 지정하세요}"
SCENARIO_FILE="${2:-$METRICS_DIR/build.scenarios}"
[ -f "$SCENARIO_FILE" ] || { echo "시나리오 파일이 없습니다: $SCENARIO_FILE" >&2; exit 1; }
SCENARIO_FILE="$(cd "$(dirname "$SCENARIO_FILE")" && pwd)/$(basename "$SCENARIO_FILE")"
if [ -e "$OUT_DIR/build-benchmark.csv" ] || [ -e "$OUT_DIR/build-env.json" ]; then
  echo "이미 결과가 있습니다. 다른 OUT_DIR를 지정하세요: $OUT_DIR" >&2; exit 1
fi
mkdir -p "$OUT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"

# 측정 전후 전원·발열 상태(00-baseline.md 3.1). 실패해도 측정은 진행한다.
power_before="$(pmset -g batt 2>&1 | head -1 || true)"
therm_before="$(pmset -g therm 2>&1 | tr '\n' ' ' || true)"

command -v gradle-profiler >/dev/null || { echo "gradle-profiler가 없습니다 (brew install gradle-profiler)" >&2; exit 1; }

ensure_worktree

PROFILER_OUT="$WORK_DIR/profile-out-$(date +%Y%m%d-%H%M%S)"
started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# --benchmark: 시간 측정 모드(프로파일러 미부착)
# 데몬은 gradle-profiler가 띄운 warm 데몬을 반복 간 재사용한다(기본 동작).
gradle-profiler --benchmark \
  --project-dir "$PROJECT_DIR" \
  --scenario-file "$SCENARIO_FILE" \
  --gradle-user-home "$GRADLE_HOME_DIR" \
  --output-dir "$PROFILER_OUT"

finished_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
power_after="$(pmset -g batt 2>&1 | head -1 || true)"
therm_after="$(pmset -g therm 2>&1 | tr '\n' ' ' || true)"

# 원본 측정값만 저장소로 옮긴다. HTML 리포트에는 로컬 경로가 들어 있어 옮기지 않는다.
cp "$PROFILER_OUT/benchmark.csv" "$OUT_DIR/build-benchmark.csv"
write_env_json "$OUT_DIR/build-env.json"
python3 - "$OUT_DIR/build-env.json" "$started_at" "$finished_at" "$(gradle-profiler --version 2>&1 | head -1)" \
  "$(grep -E '^distributionUrl' "$PROJECT_DIR/gradle/wrapper/gradle-wrapper.properties" | sed -E 's/.*gradle-([0-9.]+)-.*/\1/')" \
  "$PROJECT_DIR/gradle.properties" "$(basename "$SCENARIO_FILE")" \
  "$power_before" "$therm_before" "$power_after" "$therm_after" <<'PY'
import json, sys
(path, started, finished, prof_ver, gradle_ver, props_path, scenario_file,
 power_before, therm_before, power_after, therm_after) = sys.argv[1:]
props = {}
for line in open(props_path, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        props[k.strip()] = v.strip()
env = json.load(open(path))
env.update({
    "started_at": started,
    "finished_at": finished,
    "gradle_profiler_version": prof_ver,
    "gradle_version": gradle_ver,
    "org.gradle.caching": props.get("org.gradle.caching", "unset (false)"),
    "org.gradle.configuration-cache": props.get("org.gradle.configuration-cache",
                                                props.get("org.gradle.unsafe.configuration-cache", "unset (false)")),
    "org.gradle.parallel": props.get("org.gradle.parallel", "unset (false)"),
    "org.gradle.jvmargs": props.get("org.gradle.jvmargs", "unset"),
    "scenario_file": scenario_file,
    "power_before": power_before.strip(),
    "thermal_before": " ".join(therm_before.split()),
    "power_after": power_after.strip(),
    "thermal_after": " ".join(therm_after.split()),
})
json.dump(env, open(path, "w"), ensure_ascii=False, indent=2)
PY

echo "저장: $OUT_DIR/build-benchmark.csv, $OUT_DIR/build-env.json"
echo "gradle-profiler 전체 결과(HTML 포함, 저장소 밖): $PROFILER_OUT"
