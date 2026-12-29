# ADR-0004: Android Lint와 중복률 측정 도구 추가

- 상태: 승인
- 날짜: 2026-12-29
- 승인 근거: 2026-12-29 개발자 승인
- 변경 규칙: 승인된 ADR의 결정 내용은 수정하지 않는다. 결정을 바꾸려면 새 ADR을 작성하고, 이 문서의 상태만 "대체됨(ADR 번호)"으로 바꾼다(`plan.md` 7.1)

## 배경

- ADR-0003은 Android Lint를 Quality Gate에 넣을지와 중복률을 잴 도구를 정하지 않았다.
- 중복률은 `plan.md` 6.1의 코드 품질 지표다. Detekt 1.23.8의 기본 설정 파일에서 이름에 중복(duplication)이 들어간 규칙은 문자열 중복을 찾는 `StringLiteralDuplication`뿐이다.
- ADR-0003에서 정한 도구와 버전은 바꾸지 않는다.

## 도구별 개념과 동작 원리

### 안드로이드 검사: Android Lint

- 앱을 실행하지 않고 프로젝트의 소스 파일(Kotlin, XML, 아이콘, ProGuard 설정 등)을 읽어 정확성, 보안, 성능, 사용성, 접근성, 국제화 문제를 찾는다.
- 문제마다 심각도(`informational`, `warning`, `error`, `fatal`)가 있다. 기본 설정(`abortOnError`)에서는 오류가 있으면 빌드가 중단된다.
- 이미 있는 문제를 baseline 파일로 저장해 두면 그 뒤에는 새로 생긴 문제만 보고한다.

### 중복률: PMD CPD

- 소스 코드를 토큰으로 나누고, 정한 토큰 수 이상 같은 부분을 찾아 보고한다. 문자열 검색 알고리즘(Karp-Rabin)을 쓴다.
- 최소 토큰 수(`--minimum-tokens`)는 반드시 정해야 한다. 공식 문서의 예시는 100이다.

## 검토한 대안

| 항목 | 대안 | 확인한 내용 | 판단 |
|---|---|---|---|
| Android Lint | 통과 조건에 넣음(오류만) | 플러그인이나 의존성을 추가하지 않고 Gradle `lint` 태스크로 실행한다. 기본 설정에서 오류가 있으면 빌드가 중단된다 | 선택 |
| Android Lint | 넣지 않음 | 공식 문서는 CI에서 Lint를 실행하라고 권한다 | 제외 |
| 중복률 | PMD CPD 7.31.0 | Kotlin을 지원한다. `d36a22e`에서 실행해 중복 5곳, 658줄(12.1%)을 찾았다 | 선택 |
| 중복률 | Detekt | 코드 중복을 재는 규칙을 기본 설정 파일에서 찾지 못했다 | 제외 |

## 결정

| 항목 | 도구 | 버전 | 쓰는 방법 |
|---|---|---|---|
| 안드로이드 검사 | Android Lint | AGP 8.11.1에서 제공하는 버전 | 통과 조건. 오류 0개 |
| 중복률 | PMD CPD | 7.31.0 | 측정만. 앱 코드에서 100토큰 이상. 빌드에 넣지 않고 측정 스크립트에서 실행 |

기준값과 적용 시점은 `docs/ai-automation/quality-standards.md`를 따른다.

## 확인 결과

2026-12-29에 `d36a22e`에 검사 설정을 추가한 상태(커밋 전)로 `lintDebug`를 실행했다. 안드로이드 모듈 10개에서 오류 0개, 경고 135개가 나왔다. 오류가 없으므로 Lint의 기존 오류 목록은 만들지 않는다.

## 승인 후 할 일

- 이 문서의 상태를 "승인"으로 바꾸고 승인 근거를 적는다(`plan.md` 7.1).
- 이 ADR 경로를 `.claude/settings.json`의 `ask` 규칙에 추가한다(`plan.md` 7.1 적용 방법).
- `project.md` 2절 도구 표에 Android Lint를, 3절 측정 도구 표의 코드 품질에 PMD CPD를 추가한다.

## 출처

- Android Lint: https://developer.android.com/studio/write/lint
- PMD CPD: https://docs.pmd-code.org/latest/pmd_userdocs_cpd.html
- PMD 7.31.0: https://github.com/pmd/pmd/releases/tag/pmd_releases%2F7.31.0
