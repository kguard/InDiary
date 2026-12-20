#!/usr/bin/env bash
# 앱 크기 측정 (00-baseline.md 3.2)
#
# 기준 커밋 worktree에서 clean 후 assembleRelease, bundleRelease를 반복하고
# 서명 전 APK·AAB의 바이트 크기와 SHA-256을 CSV로 저장한다.
# 크기는 결정적이어야 하므로 반복은 재현성 확인용이다(해시가 다르면 경고).
#
# 사용: docs/ai-automation/metrics/measure-app-size.sh <OUT_DIR> [반복 횟수, 기본 3]
# OUT_DIR에 이 스크립트의 결과 파일(app-size.csv, app-size-env.json)이 이미 있으면
# 덮어쓰지 않고 중단한다(측정 기록은 추가만, plan.md 7.1). 다른 측정의 파일은 상관없다.

source "$(dirname "$0")/common.sh"

OUT_DIR="${1:?결과 저장 경로를 지정하세요}"
RUNS="${2:-3}"
if [ -e "$OUT_DIR/app-size.csv" ] || [ -e "$OUT_DIR/app-size-env.json" ]; then
  echo "이미 결과가 있습니다. 다른 OUT_DIR를 지정하세요: $OUT_DIR" >&2; exit 1
fi
mkdir -p "$OUT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"

ensure_worktree

APK="$PROJECT_DIR/app/build/outputs/apk/release/app-release-unsigned.apk"
AAB="$PROJECT_DIR/app/build/outputs/bundle/release/app-release.aab"
CSV="$OUT_DIR/app-size.csv"
started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

echo "run,artifact,file,bytes,sha256" > "$CSV"
for i in $(seq 1 "$RUNS"); do
  echo "== run $i/$RUNS"
  # 빌드 캐시를 쓰지 않는 프로젝트 설정 그대로, 매번 clean에서 만든다.
  # 기준 커밋의 gradlew에 실행 권한이 없어(100644) sh로 실행한다.
  (cd "$PROJECT_DIR" && sh ./gradlew --gradle-user-home "$GRADLE_HOME_DIR" clean assembleRelease bundleRelease)
  for pair in "apk:$APK" "aab:$AAB"; do
    kind="${pair%%:*}"; file="${pair#*:}"
    [ -f "$file" ] || { echo "산출물이 없습니다: $file" >&2; exit 1; }
    echo "$i,$kind,${file#$PROJECT_DIR/},$(stat -f %z "$file"),$(shasum -a 256 "$file" | cut -d' ' -f1)" >> "$CSV"
  done
done

finished_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
write_env_json "$OUT_DIR/app-size-env.json"
python3 - "$OUT_DIR/app-size-env.json" "$started_at" "$finished_at" <<'PY'
import json, sys
path, started, finished = sys.argv[1:]
env = json.load(open(path))
env.update({"started_at": started, "finished_at": finished})
json.dump(env, open(path, "w"), ensure_ascii=False, indent=2)
PY

for kind in apk aab; do
  n=$(awk -F, -v k="$kind" '$2==k{print $5}' "$CSV" | sort -u | wc -l | tr -d ' ')
  [ "$n" = 1 ] || echo "경고: $kind 해시가 반복마다 다릅니다(비결정적 빌드). 크기 차이를 확인하세요." >&2
done
cat "$CSV"
