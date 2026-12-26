# ADR-0002: 1단계 품질 검사 도구 선택

- 상태: 대체됨(ADR-0003)
- 날짜: 2026-12-22
- 승인 근거: 2026-12-22 개발자 승인
- 변경 규칙: 승인된 ADR의 결정 내용은 수정하지 않는다. 결정을 바꾸려면 새 ADR을 작성하고, 이 문서의 상태만 "대체됨(ADR 번호)"으로 바꾼다(`plan.md` 7.1)
- 정정 내역: 2026-12-22 개발자 지시로 정정. Konsist 개념 설명과 "이 ADR에서 정하지 않은 것"에 `konsistTest` 소스 세트가 안드로이드에서 지원되지 않는다는 내용을 추가하고, 검토한 대안 표의 행 번호 참조("25행 참고")를 "Konsist 개념 설명 참고"로 바꿈. 결정 내용은 바꾸지 않음

## 배경

- `plan.md` 4.2는 Quality Gate에 같은 입력에 같은 결과를 내는 검사(컴파일, 테스트, 정적 분석, 아키텍처 규칙 검사, 모듈 의존 검사)를 먼저 둔다. `plan.md` 5절은 1단계 핵심 기술에 정적 분석, 아키텍처 규칙 검사, 모듈 의존 검사, 커버리지를 둔다.
- `project.md` 2절은 0단계에서 정적 분석은 Detekt, 아키텍처 규칙 검사는 Konsist, 커버리지는 Kover로 적었다. 모듈 의존 검사 방법은 ADR-0001에 따라 1단계에서 정한다.
- `plan.md` 4.11에 따라 새로 추가하는 버전은 안정 버전만 쓰고, 빌드 도구나 플랫폼 버전 설정을 바꿔야 하면 이 작업 안에서 바꾸지 않고 개발자에게 알린다. InDiary는 Kotlin 2.1.20, AGP 8.11.1, Gradle 8.13이고 Gradle을 JDK 21로 실행한다(`AGENTS.md` 6절).

## 도구별 개념과 동작 원리

### 정적 분석: Detekt

- Kotlin 코드의 코드 냄새(code smell)를 분석한다. 규칙 세트를 설정으로 조정할 수 있고, 코드 줄 수·순환 복잡도·코드 냄새 수를 바탕으로 복잡도 보고서를 만든다.
- 기존 문제를 기준선(baseline)으로 묶어 두고, 그 뒤 새로 생긴 문제만 보고하게 할 수 있다(`detektBaseline` 태스크).
- `detekt` 태스크는 분석과 복잡도 보고서를 만들고, `gradle check`를 실행할 때 함께 실행된다. 안드로이드 모듈에는 빌드 변형별 태스크(`detekt<Variant>`)가 생긴다.
- detekt는 Kotlin 컴파일러와 강하게 묶여 있어 실행할 때 특정 버전의 컴파일러가 필요하다. 다른 설정이 detekt 쪽 `kotlin-compiler-embeddable` 버전을 덮어쓰면 오류가 난다. 호환표는 detekt Gradle 플러그인 1.23.8을 컴파일할 때 쓴 버전으로 Gradle 8.12.1, Kotlin 2.0.21, AGP 8.8.1을 적고, Gradle 플러그인 버전을 표에 맞추는 것을 고려하라고 권한다. InDiary는 Kotlin 2.1.20, AGP 8.11.1, Gradle 8.13으로 표와 다르다. 표와 다른 버전에서 쓸 수 없다는 내용은 확인한 문서에 없다.

### 아키텍처 규칙 검사: Konsist

- Kotlin용 구조 검사기다. 검사 규칙을 단위 테스트로 작성하고, 클래스 이름, 패키지 구조, 공개 범위, 어노테이션, 계층 간 의존을 검사할 수 있다.
- 자체 Kotlin 컴파일러로 코드를 읽으므로 프로젝트의 Kotlin 버전과 맞출 필요가 없다. kotlin-stdlib 2.0.21 이상이 필요하고, 0.18.x는 Java 17이 필요하다. 호환성 페이지의 Kotlin 버전 설명과 호환표는 어느 Konsist 버전에 해당하는지 표시하지 않는다(문서 사이트의 예시 버전은 1.0.0-beta.1).
- 모듈의 테스트 의존성(`testImplementation`)으로 추가한다. 테스트를 분리하려면 별도 `konsistTest` 소스 세트나 `konsistTest` 모듈에 둘 수 있다. 다만 `konsistTest` 소스 세트 방식은 안드로이드에서 지원되지 않는다. 안드로이드에서는 AGP가 새 소스 세트 추가를 허용하지 않아, 테스트를 완전히 분리하려면 새 모듈이 필요하다.

### 모듈 의존 검사: Gradle 검사 태스크

- feature 모듈의 빌드 설정에 다른 feature 모듈이 의존성으로 선언되지 않았는지 검사한다(ADR-0001).
- 외부 플러그인 없이 InDiary 빌드 설정에 검사 태스크를 직접 작성한다.

### 커버리지: Kover

- JVM에서 실행되는 테스트의 커버리지를 재고 보고서를 만드는 Gradle 플러그인이다. 테스트가 실행되는 동안 클래스를 변환하는 JVM 에이전트로 줄마다 실행 횟수를 센다.
- 안드로이드에서는 로컬(호스트) 단위 테스트만 측정하고, 기기에서 실행하는 계측 테스트는 지원하지 않는다. 빌드 변형별 보고서를 만든다.
- `koverHtmlReport`, `koverXmlReport`가 보고서를 만들고, `koverVerify`가 최소 기준(`minBound`) 같은 검증 규칙을 검사한다.
- 최소 지원 버전은 Gradle 6.8.3, AGP 7.0.0이다.

## 검토한 대안

| 검사 | 대안 | 공식 문서에서 확인한 내용 | 판단 |
|---|---|---|---|
| 정적 분석 | ktlint | Kotlin 린터이고 포매터가 들어 있으며 설정 없이 쓴다. README 주요 기능 목록에 코드 냄새나 복잡도 분석이 없다 | 제외. `plan.md` 6.1 코드 품질 지표의 복잡도를 재는 근거가 없음 |
| 정적 분석 | Android Lint | Gradle `lint` 태스크로 실행하고 정확성, 보안, 성능, 사용성, 접근성, 국제화 문제를 검사한다. Kotlin 코드 냄새나 복잡도는 이 페이지에 없다 | Detekt를 대신하지 않음. Quality Gate에 함께 넣을지는 이 ADR에서 정하지 않음 |
| 정적 분석 | Detekt 2.0.0 | alpha만 나와 있다 | 제외. `plan.md` 4.11의 사전 출시 버전 |
| 아키텍처 규칙 검사 | ArchUnit | 컴파일된 Java 바이트코드를 읽어 검사한다. Kotlin으로 JUnit 테스트를 쓰는 방법은 있지만, Kotlin으로 컴파일한 바이트코드를 어떻게 분석하는지는 사용자 가이드에 없다 | 제외. Konsist는 Kotlin 2.1.x와 AGP 8 지원을 공식 호환표에 적어 두었음(Konsist 개념 설명 참고) |
| 아키텍처 규칙 검사 | Konsist 1.0.0-beta.1 | Maven Central의 최신 버전이지만 beta다 | 제외. `plan.md` 4.11의 사전 출시 버전 |
| 모듈 의존 검사 | modules-graph-assert | `allowed`, `restricted` 규칙으로 모듈 간 의존을 검사하고 `check`에 포함된다 | 제외. 외부 플러그인 없이 Gradle 검사 태스크를 직접 작성하기로 한 2026-12-22 개발자 결정 |
| 모듈 의존 검사 | dependency-analysis 플러그인 | 쓰지 않는 의존성, 직접 선언해야 할 전이 의존성, 잘못된 설정을 찾는다. 한 모듈이 다른 모듈에 의존하지 못하게 막는 규칙은 README에 없다(설정 상세는 위키에 있고, 위키는 확인하지 않았다) | 제외. ADR-0001의 검사 내용을 지원한다는 근거가 없음 |
| 커버리지 | Gradle JaCoCo 플러그인 | Java 코드의 커버리지를 재고, Java 플러그인을 적용한 프로젝트에 `jacocoTestReport`, `jacocoTestCoverageVerification`을 추가한다. 이 페이지 본문에 안드로이드 설명이 없다 | 제외. InDiary 모듈은 대부분 안드로이드 모듈 |
| 커버리지 | AGP 내장 커버리지(JaCoCo) | `enableUnitTestCoverage`, `enableAndroidTestCoverage`로 켠다. 단위 테스트와 계측 테스트를 합친 보고서(`testAllSuites`)는 실험 기능이고 AGP 9.5.0-alpha05 이상이 필요하다(InDiary는 AGP 8.11.1). 커버리지가 기준보다 낮을 때 빌드를 실패시키는 검증 규칙은 이 페이지에 없다 | 제외. 최소 기준 검증 규칙(`koverVerify`, `minBound`)이 Kover 문서에는 있음 |

## 결정

| 검사 | 도구 | 버전 |
|---|---|---|
| 정적 분석 | Detekt (`io.gitlab.arturbosch.detekt`) | 1.23.8 |
| 아키텍처 규칙 검사 | Konsist (`com.lemonappdev:konsist`) | 0.18.1 |
| 모듈 의존 검사 | Gradle 검사 태스크(직접 작성) | - |
| 커버리지 | Kover (`org.jetbrains.kotlinx.kover`) | 0.9.11 |

- 버전은 2026-12-22에 Maven Central `maven-metadata.xml`의 버전 목록으로 확인했다(파일의 `lastUpdated`: Detekt 20250221, Kover 20260929, Konsist 20261104). Konsist는 이 파일의 `release` 값이 1.0.0-beta.1(사전 출시 버전)이라, 목록에서 그 앞의 정식 버전 0.18.1을 쓴다.
- 모듈 의존 검사를 Gradle 검사 태스크로 하는 것은 2026-12-22 개발자 결정이다.
- Detekt 1.23.8은 Kotlin 2.0.21로 빌드되었고, detekt 문서 사이트는 이 버전을 더 이상 활발히 유지하지 않는 버전으로 표시한다. Detekt 2.0 정식 버전이 나오면 `plan.md` 4.11의 정기 업데이트 규칙(2단계부터 적용, 메이저 업데이트는 Issue로 처리)을 따른다.

## 이 ADR에서 정하지 않은 것

- Konsist 테스트를 둘 위치(모듈의 테스트 소스 세트, `konsistTest` 모듈). `konsistTest` 소스 세트는 안드로이드에서 지원되지 않는다(Konsist 개념 설명 참고).
- Detekt 기준선(baseline)을 쓸지와 검사 기준값.
- Android Lint를 Quality Gate에 넣을지.
- `plan.md` 6.1 코드 품질 지표의 중복률을 잴 도구. 확인한 Detekt 문서(1.23.8 소개)의 복잡도 보고서 항목(코드 줄 수, 순환 복잡도, 코드 냄새 수)에 중복률이 없다.

## 승인 후 할 일

- 이 문서의 상태를 "승인"으로 바꾸고 승인 근거를 적는다(`plan.md` 7.1).
- `project.md` 2절 모듈 의존 검사 행의 "Gradle 검사 태스크 또는 의존성 분석 플러그인(방법은 1단계에서 결정, ADR-0001)"을 이 결정에 맞게 고친다.
- 이 ADR 경로를 `.claude/settings.json`의 `ask` 규칙에 추가한다(`plan.md` 7.1 적용 방법).
- 도구를 추가하면서 생기는 검사 설정 파일 경로를 `project.md` 기준 문서와 검사 설정 경로 표와 `ask` 규칙에 추가한다(`project.md` 2절).

## 출처

- Detekt 1.23.8 소개: https://detekt.dev/docs/1.23.8/intro
- Detekt 1.23.8 Gradle: https://detekt.dev/docs/1.23.8/gettingstarted/gradle
- Detekt 호환표: https://detekt.dev/docs/introduction/compatibility
- Detekt 릴리스: https://github.com/detekt/detekt/releases
- Detekt Gradle 플러그인 버전: https://repo1.maven.org/maven2/io/gitlab/arturbosch/detekt/detekt-gradle-plugin/maven-metadata.xml
- Konsist 소개: https://docs.konsist.lemonappdev.com/
- Konsist 의존성 추가: https://docs.konsist.lemonappdev.com/getting-started/getting-started/add-konsist-dependency.md
- Konsist 테스트 분리: https://docs.konsist.lemonappdev.com/advanced/isolate-konsist-tests.md
- Konsist 호환성: https://docs.konsist.lemonappdev.com/help/compatibility.md
- Konsist 버전: https://repo1.maven.org/maven2/com/lemonappdev/konsist/maven-metadata.xml
- Kover Gradle 플러그인: https://kotlin.github.io/kotlinx-kover/gradle-plugin/
- Kover README: https://github.com/Kotlin/kotlinx-kover
- Kover 버전: https://repo1.maven.org/maven2/org/jetbrains/kotlinx/kover-gradle-plugin/maven-metadata.xml
- ktlint: https://github.com/pinterest/ktlint
- Android Lint: https://developer.android.com/studio/write/lint
- ArchUnit 사용자 가이드: https://www.archunit.org/userguide/html/000_Index.html
- modules-graph-assert: https://github.com/jraska/modules-graph-assert
- dependency-analysis 플러그인: https://github.com/autonomousapps/dependency-analysis-gradle-plugin
- Gradle JaCoCo 플러그인: https://docs.gradle.org/current/userguide/jacoco_plugin.html
- AGP 코드 커버리지: https://developer.android.com/studio/test/coverage-report
