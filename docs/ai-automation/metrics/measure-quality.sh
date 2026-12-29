#!/usr/bin/env bash
# 코드 품질, 커버리지, 테스트 측정 (00-baseline.md 3.6, quality-standards.md 2절)
#
# 측정 커밋의 worktree에서 clean 후 Detekt와 Kover를 반복 실행하고
# 모듈별 경고 수·복잡도, 라인 커버리지, 테스트 수·실행 시간, 중복률을 CSV로 저장한다.
# 측정 커밋에 도구 설정이 없으면 TOOLS_COMMIT의 빌드 설정만 적용한다. 앱 코드는 바꾸지 않는다.
# 경고 수는 기존 경고 목록(config/detekt/baseline)을 적용하지 않은 전체 수다.
# 테스트 실행 시간을 뺀 값은 결정적이어야 하므로 반복은 재현성 확인용이다(값이 다르면 경고).
#
# 환경 변수(선택)
#   TOOLS_COMMIT  적용할 도구 설정의 커밋. 기본: 도구를 처음 추가한 커밋(기본 설정)
#
# 사용: docs/ai-automation/metrics/measure-quality.sh <OUT_DIR> [반복 횟수, 기본 3]
# OUT_DIR에 이 스크립트의 결과 파일이 이미 있으면 덮어쓰지 않고 중단한다(plan.md 7.1).
# 도구 보고서 원본은 저장소의 build/quality-<커밋>/에 복사한다(커밋되지 않음).

# 다른 측정의 worktree에 도구 설정이 섞이지 않도록 별도 WORK_DIR를 쓴다.
WORK_DIR="${WORK_DIR:-${TMPDIR:-/tmp}/indiary-quality-metrics}"
source "$(dirname "$0")/common.sh"

# 도구 설정이 들어간 커밋 범위(1단계 3번 작업)
TOOLS_BASE=7ad6547eb810de372957b291c78cce037bf95eaa
TOOLS_COMMIT="$(git -C "$REPO_ROOT" rev-parse "${TOOLS_COMMIT:-27f545378e9febfeaf9f3058e74c68b4858be71a}^{commit}")"
TOOLS_PATHS=(app/build.gradle.kts build.gradle.kts gradle/libs.versions.toml build-logic config/detekt)

# 중복률 도구(ADR-0004). 처음 한 번 내려받아 WORK_DIR에 둔다.
PMD_VERSION=7.31.0
PMD_SHA256=bbffa3d79e76af8079b2c879ef47d1dff083f42b15384d08b54b15263c077925
CPD_MINIMUM_TOKENS=100

OUT_DIR="${1:?결과 저장 경로를 지정하세요}"
RUNS="${2:-3}"
for f in quality-detekt.csv quality-coverage.csv quality-tests.csv quality-duplication.csv quality-env.json; do
  if [ -e "$OUT_DIR/$f" ]; then
    echo "이미 결과가 있습니다. 다른 OUT_DIR를 지정하세요: $OUT_DIR" >&2; exit 1
  fi
done
REPORT_DIR="$REPO_ROOT/build/quality-$SHORT_SHA"
if [ -e "$REPORT_DIR" ]; then
  echo "이전 보고서가 있습니다. 옮기거나 지운 뒤 실행하세요: $REPORT_DIR" >&2; exit 1
fi

ensure_worktree
if [ ! -f "$PROJECT_DIR/build-logic/convention/src/main/kotlin/QualityConventionPlugin.kt" ]; then
  echo "== 도구 설정 적용: ${TOOLS_COMMIT:0:7}"
  git -C "$REPO_ROOT" diff --binary "$TOOLS_BASE" "$TOOLS_COMMIT" -- "${TOOLS_PATHS[@]}" \
    | git -C "$PROJECT_DIR" apply
fi
# 전체 경고 수를 세기 위해 측정용 worktree에서만 기존 경고 목록을 뺀다.
rm -rf "$PROJECT_DIR/config/detekt/baseline"

PMD_DIR="$WORK_DIR/pmd-bin-$PMD_VERSION"
if [ ! -x "$PMD_DIR/bin/pmd" ]; then
  curl -fsSL -o "$WORK_DIR/pmd.zip" \
    "https://github.com/pmd/pmd/releases/download/pmd_releases%2F$PMD_VERSION/pmd-dist-$PMD_VERSION-bin.zip"
  echo "$PMD_SHA256  $WORK_DIR/pmd.zip" | shasum -a 256 -c - >/dev/null \
    || { echo "PMD 파일의 SHA-256이 다릅니다: $WORK_DIR/pmd.zip" >&2; exit 1; }
  unzip -q -o "$WORK_DIR/pmd.zip" -d "$WORK_DIR"
fi

mkdir -p "$OUT_DIR" "$REPORT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"
started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

for i in $(seq 1 "$RUNS"); do
  echo "== run $i/$RUNS"
  run_dir="$REPORT_DIR/run-$i"; mkdir -p "$run_dir"
  # 발견된 문제가 있으면 detekt 태스크가 실패하므로 종료 코드로 중단하지 않고, 아래에서 원인과 보고서를 확인한다.
  detekt_status=0
  (cd "$PROJECT_DIR" && sh ./gradlew clean detekt --continue) > "$run_dir/detekt.log" 2>&1 || detekt_status=$?
  if [ "$detekt_status" != 0 ]; then
    other="$(grep -A2 '^\* What went wrong:' "$run_dir/detekt.log" | grep '^> ' | grep -v 'Analysis failed with' || true)"
    if [ -n "$other" ] || ! grep -q 'Analysis failed with' "$run_dir/detekt.log"; then
      echo "Detekt가 발견된 문제가 아닌 이유로 실패했습니다: $run_dir/detekt.log" >&2; exit 1
    fi
  fi
  (cd "$PROJECT_DIR" && sh ./gradlew :koverXmlReport :koverLog) > "$run_dir/kover.log" 2>&1 \
    || { echo "Kover 실행이 실패했습니다: $run_dir/kover.log" >&2; exit 1; }
  cpd_dirs=()
  for d in "$PROJECT_DIR"/app/src/main "$PROJECT_DIR"/core/*/src/main "$PROJECT_DIR"/feature/*/src/main; do
    if [ -d "$d" ]; then cpd_dirs+=(--dir "$d"); fi
  done
  "$PMD_DIR/bin/pmd" cpd --minimum-tokens "$CPD_MINIMUM_TOKENS" --language kotlin --format xml \
    --no-fail-on-violation "${cpd_dirs[@]}" > "$run_dir/cpd.xml" 2> "$run_dir/cpd.log" \
    || { echo "CPD 실행이 실패했습니다: $run_dir/cpd.log" >&2; exit 1; }
  python3 - "$PROJECT_DIR" "$run_dir" "$i" "$OUT_DIR" <<'PY'
import collections, csv, glob, os, re, shutil, sys
import xml.etree.ElementTree as ET
project, run_dir, run, out = sys.argv[1:]
settings = open(os.path.join(project, "settings.gradle.kts"), encoding="utf-8").read()
modules = [m.strip(":").replace(":", "/") for m in re.findall(r'^include\("([^"]+)"\)', settings, re.M)]
modules = [m for m in modules if os.path.exists(os.path.join(project, m, "build.gradle.kts"))]
rows = []
for m in modules:
    src = os.path.join(project, m, "build/reports/detekt")
    dst = os.path.join(run_dir, m.replace("/", "-"))
    os.makedirs(dst)
    for name in ("detekt.xml", "detekt.md"):
        shutil.copy(os.path.join(src, name), dst)
    issues = sum(1 for _ in ET.parse(os.path.join(src, "detekt.xml")).iter("error"))
    md = open(os.path.join(src, "detekt.md"), encoding="utf-8").read()
    num = lambda label: int(re.search(r"([\d,]+) " + re.escape(label), md).group(1).replace(",", ""))
    if num("number of total code smells") != issues:
        sys.exit(f"{m}: detekt.xml과 detekt.md의 발견 수가 다릅니다")
    rows.append([run, m, issues, num("cyclomatic complexity (mcc)"), num("cognitive complexity"), num("source lines of code (sloc)")])
rows.append([run, "TOTAL"] + [sum(r[c] for r in rows) for c in range(2, 6)])
kover = os.path.join(project, "build/reports/kover/report.xml")
shutil.copy(kover, os.path.join(run_dir, "kover-report.xml"))
line = next(c for c in ET.parse(kover).getroot().findall("counter") if c.get("type") == "LINE")
missed, covered = int(line.get("missed")), int(line.get("covered"))
def append(name, header, data):
    path = os.path.join(out, name); new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if new: w.writerow(header)
        w.writerows(data)
append("quality-detekt.csv", ["run", "module", "issues", "cyclomatic_complexity", "cognitive_complexity", "sloc"], rows)
append("quality-coverage.csv", ["run", "line_missed", "line_covered", "line_coverage_percent"], [[run, missed, covered, round(100 * covered / (missed + covered), 4)]])

# 테스트: testDebugUnitTest와 JVM 모듈의 test 결과만 센다(release 단위 테스트는 같은 테스트라 뺀다).
totals = collections.Counter(); seconds = 0.0
for m in modules:
    for task in ("testDebugUnitTest", "test"):
        for path in glob.glob(os.path.join(project, m, "build/test-results", task, "*.xml")):
            suite = ET.parse(path).getroot()
            for key in ("tests", "failures", "errors", "skipped"):
                totals[key] += int(suite.get(key, 0))
            seconds += float(suite.get("time", 0))
append("quality-tests.csv", ["run", "tests", "failures", "errors", "skipped", "duration_ms"],
       [[run, totals["tests"], totals["failures"], totals["errors"], totals["skipped"], round(seconds * 1000)]])

# 중복률: 여러 중복에 포함된 줄은 한 번만 세고, 전체 줄에는 빈 줄과 주석도 포함한다.
local = lambda e: e.tag.rsplit("}", 1)[-1]
duplicated = collections.defaultdict(set); count = 0
for dup in ET.parse(os.path.join(run_dir, "cpd.xml")).getroot():
    if local(dup) != "duplication":
        continue
    count += 1
    for f in dup:
        if local(f) == "file":
            duplicated[f.get("path")].update(range(int(f.get("line")), int(f.get("endline")) + 1))
dup_lines = sum(len(v) for v in duplicated.values())
total_lines = 0
for m in modules:
    for path in glob.glob(os.path.join(project, m, "src/main/**/*.kt"), recursive=True):
        with open(path, encoding="utf-8") as f:
            total_lines += len(f.read().splitlines())
append("quality-duplication.csv", ["run", "duplications", "duplicated_lines", "total_lines", "duplicated_percent"],
       [[run, count, dup_lines, total_lines, round(100 * dup_lines / total_lines, 4)]])
PY
done

finished_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
write_env_json "$OUT_DIR/quality-env.json"
python3 - "$OUT_DIR/quality-env.json" "$started_at" "$finished_at" "$TOOLS_COMMIT" "$PMD_VERSION" "$CPD_MINIMUM_TOKENS" <<'PY'
import json, sys
path, started, finished, tools, pmd, tokens = sys.argv[1:]
env = json.load(open(path))
env.update({"started_at": started, "finished_at": finished, "tools_commit": tools,
            "pmd_version": pmd, "cpd_minimum_tokens": int(tokens)})
json.dump(env, open(path, "w"), ensure_ascii=False, indent=2)
PY

for f in quality-detekt.csv quality-coverage.csv quality-duplication.csv; do
  n=$(for i in $(seq 1 "$RUNS"); do grep "^$i," "$OUT_DIR/$f" | cut -d, -f2- | shasum -a 256; done | sort -u | wc -l | tr -d ' ')
  [ "$n" = 1 ] || echo "경고: $f 값이 반복마다 다릅니다." >&2
done

# 도구 설정을 적용한 측정용 worktree를 정리한다.
git -C "$REPO_ROOT" worktree remove --force "$PROJECT_DIR"
grep -E 'run|TOTAL' "$OUT_DIR/quality-detekt.csv"
cat "$OUT_DIR/quality-coverage.csv" "$OUT_DIR/quality-tests.csv" "$OUT_DIR/quality-duplication.csv"
