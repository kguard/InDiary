#!/usr/bin/env bash
# 측정 스크립트 공통 설정. 직접 실행하지 않고 source 한다.
#
# 환경 변수(선택)
#   BASELINE_COMMIT  측정할 커밋. 기본: 기준 커밋(00-baseline.md 1절)
#   WORK_DIR         측정용 worktree, Gradle user home, 임시 결과를 둘 곳. 저장소 밖이어야 한다
#   JDK_VERSION      Gradle을 실행할 JDK 메이저 버전. 기본 21 (Gradle 8.13은 JDK 25에서 실행 불가)

set -euo pipefail

METRICS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$METRICS_DIR" rev-parse --show-toplevel)"

BASELINE_COMMIT="${BASELINE_COMMIT:-850c3f86b0c886792c6679ab00d1124b103e721c}"
WORK_DIR="${WORK_DIR:-${TMPDIR:-/tmp}/indiary-metrics}"
JDK_VERSION="${JDK_VERSION:-21}"

SHORT_SHA="${BASELINE_COMMIT:0:7}"
PROJECT_DIR="$WORK_DIR/worktree-$SHORT_SHA"
# ~/.gradle의 사용자 설정·init 스크립트가 측정에 섞이지 않도록 별도 Gradle user home을 쓴다.
GRADLE_HOME_DIR="$WORK_DIR/gradle-user-home"

case "$WORK_DIR" in
  "$REPO_ROOT"|"$REPO_ROOT"/*) echo "WORK_DIR는 저장소 밖이어야 합니다: $WORK_DIR" >&2; exit 1 ;;
esac

JAVA_HOME="$(/usr/libexec/java_home -v "$JDK_VERSION")"
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"

# 측정 대상 커밋을 별도 worktree로 준비한다. 기존 작업 트리와 main 브랜치는 건드리지 않는다.
ensure_worktree() {
  mkdir -p "$WORK_DIR"
  if [ ! -d "$PROJECT_DIR" ]; then
    git -C "$REPO_ROOT" worktree add --detach "$PROJECT_DIR" "$BASELINE_COMMIT"
  fi
  local head
  head="$(git -C "$PROJECT_DIR" rev-parse HEAD)"
  if [ "$head" != "$BASELINE_COMMIT" ]; then
    echo "worktree HEAD($head)가 측정 커밋과 다릅니다" >&2; exit 1
  fi
  if [ -n "$(git -C "$PROJECT_DIR" status --porcelain --untracked-files=no)" ]; then
    echo "worktree에 커밋되지 않은 변경이 있습니다: $PROJECT_DIR" >&2; exit 1
  fi
  # SDK 경로만 담긴 local.properties(저장소에 없는 파일)를 복사한다.
  if [ ! -f "$PROJECT_DIR/local.properties" ] && [ -f "$REPO_ROOT/local.properties" ]; then
    cp "$REPO_ROOT/local.properties" "$PROJECT_DIR/local.properties"
  fi
}

# 측정 환경 기록용 정보(측정 기록 JSON에 들어간다). 시리얼 번호 등 고유 식별자는 넣지 않는다.
write_env_json() {
  local out="$1"
  local mem_gb
  mem_gb=$(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 ))
  python3 - "$out" <<PY
import json, sys
json.dump({
  "machine_model": "$(sysctl -n hw.model)",
  "cpu": "$(sysctl -n machdep.cpu.brand_string)",
  "memory_gb": $mem_gb,
  "os": "macOS $(sw_vers -productVersion) ($(sw_vers -buildVersion))",
  "jdk": "$("$JAVA_HOME/bin/java" -XshowSettings:properties -version 2>&1 | awk -F'= ' '/java.runtime.version/{print $2}') ($("$JAVA_HOME/bin/java" -XshowSettings:properties -version 2>&1 | awk -F'= ' '/java.vendor =/{print $2}'))",
  "commit": "$BASELINE_COMMIT",
}, open(sys.argv[1], "w"), ensure_ascii=False, indent=2)
PY
}
