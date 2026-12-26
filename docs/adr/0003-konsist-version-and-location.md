# ADR-0003: Konsist 버전 변경과 테스트 위치

- 상태: 승인
- 날짜: 2026-12-23
- 승인 근거: 2026-12-23 개발자 승인
- 대체하는 ADR: ADR-0002
- 변경 규칙: 승인된 ADR의 결정 내용은 수정하지 않는다. 결정을 바꾸려면 새 ADR을 작성하고, 이 문서의 상태만 "대체됨(ADR 번호)"으로 바꾼다(`plan.md` 7.1)

## 배경

- ADR-0002는 Konsist 버전을 0.18.1로 정하고, Konsist 테스트를 둘 위치는 정하지 않았다.
- 2026-12-22에 Konsist 0.18.1을 `:app`의 `testImplementation`으로 추가하자 `:app:compileDebugUnitTestKotlin`이 실패했다. 오류는 `kotlin-stdlib-2.4.21.jar`의 메타데이터 버전이 2.4.0이고 컴파일러가 기대하는 버전은 2.1.0이라는 내용이다.
- Konsist 0.18.1은 `kotlin-stdlib-jdk8`과 `kotlin-compiler-embeddable` 2.4.21에 의존한다. InDiary의 Kotlin은 2.1.20이다.
- ADR-0002는 Konsist 호환성 페이지를 근거로 "프로젝트의 Kotlin 버전과 맞출 필요가 없다"고 적었다. 0.18.1을 `:app`에 추가했을 때의 결과는 이 설명과 달랐다.

## 검토한 대안

| 대안 | 확인한 내용 | 판단 |
|---|---|---|
| Konsist 0.17.3 | Kotlin 2.0.21에 의존한다. `:app`의 단위 테스트가 컴파일되고 통과했다 | 선택 |
| Konsist 0.18.0 | 0.18.1과 같이 Kotlin 2.4.21에 의존한다 | 제외 |
| Konsist 1.0.0-beta.1 | 사전 출시 버전이다 | 제외. `plan.md` 4.11 |
| Konsist 0.18.1을 별도 모듈에 둠 | 실행해 보지 않았다 | 제외. 0.17.3이 개발자가 정한 위치에서 동작함 |
| Kotlin 버전을 올림 | 빌드 도구 버전 변경이다 | 제외. `plan.md` 4.11에 따라 이 작업 안에서 바꾸지 않음 |
| `kotlin-stdlib` 버전을 강제하거나 제외 | 실행해 보지 않았다 | 제외. `AGENTS.md` 4절의 우회 설정 금지 |

## 결정

| 검사 | 도구 | 버전 | ADR-0002와 비교 |
|---|---|---|---|
| 정적 분석 | Detekt (`io.gitlab.arturbosch.detekt`) | 1.23.8 | 같음 |
| 아키텍처 규칙 검사 | Konsist (`com.lemonappdev:konsist`) | 0.17.3 | 0.18.1에서 변경 |
| 모듈 의존 검사 | Gradle 검사 태스크(직접 작성, `checkFeatureDependencies`) | - | 같음 |
| 커버리지 | Kover (`org.jetbrains.kotlinx.kover`) | 0.9.11 | 같음 |

- Konsist 테스트는 `:app` 모듈의 `test` 소스 세트에 둔다(2026-12-22 개발자 결정).
- Detekt, Kover, Gradle 검사 태스크의 선택 이유와 검토한 대안은 ADR-0002를 참고한다.

## 확인 결과

2026-12-23에 `7ad6547`에 도구 설정을 추가한 상태(커밋 전)로 실행했다.

| 명령 | 결과 |
|---|---|
| `testDebugUnitTest :core:model:test` | 성공. 테스트 9개 통과. `:core:model`은 테스트 소스가 없음 |
| `detekt --continue` | 11개 모듈 모두 발견된 문제로 실패(합계 213개). Kotlin 버전 오류 없음 |
| `:koverXmlReport :koverLog` | 성공. 라인 커버리지 0%(3,230줄 중 0줄) |
| `checkFeatureDependencies` | `:feature:person` → `:feature:memory` 의존을 찾아 실패(ADR-0001 적용 전이라 예상한 결과) |
| Konsist 임시 테스트(실행 후 삭제) | 성공. Kotlin 파일 93개(임시 파일 포함)를 읽고, `PersonDetailScreen.kt`의 `feature:memory` import 1건을 찾음 |

## 이 ADR에서 정하지 않은 것

- Detekt 기준선(baseline)을 쓸지와 검사 기준값.
- Kover 집계에서 생성 코드(Hilt, databinding 등)를 제외할지와 커버리지 기준값.
- Android Lint를 Quality Gate에 넣을지.
- `plan.md` 6.1 코드 품질 지표의 중복률을 잴 도구.
- Konsist 테스트가 Gradle의 최신 상태 판단(up-to-date)으로 생략되지 않게 할 방법.

## 승인 후 할 일

- 이 문서의 상태를 "승인"으로 바꾸고 승인 근거를 적는다(`plan.md` 7.1).
- ADR-0002의 상태를 "대체됨(ADR-0003)"으로 바꾼다(`plan.md` 7.1).
- 이 ADR 경로를 `.claude/settings.json`의 `ask` 규칙에 추가한다(`plan.md` 7.1 적용 방법).
- `project.md` 2절 모듈 의존 검사 행과 빌드 설정 주석의 "ADR-0002"를 "ADR-0003"으로 바꾼다.
- 검사 설정 파일 경로를 `project.md` 기준 문서와 검사 설정 경로 표와 `ask` 규칙에 추가한다(ADR-0002에서 이어받음).
- `AGENTS.md` 7절과 8절, `project.md` 2절의 도구 상태를 실제에 맞게 고친다.

## 출처

- Konsist 0.17.3 의존성: https://repo1.maven.org/maven2/com/lemonappdev/konsist/0.17.3/konsist-0.17.3.pom
- Konsist 0.18.0 의존성: https://repo1.maven.org/maven2/com/lemonappdev/konsist/0.18.0/konsist-0.18.0.pom
- Konsist 0.18.1 의존성: https://repo1.maven.org/maven2/com/lemonappdev/konsist/0.18.1/konsist-0.18.1.pom
- Konsist 호환성: https://docs.konsist.lemonappdev.com/help/compatibility.md
