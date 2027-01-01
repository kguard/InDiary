# InDiary AI 자동화 적용

공통 원칙은 `plan.md`를 따르고, 이 문서에는 InDiary에 적용하는 값(프로젝트 개요, 도구와 명령, 측정 도구, 병렬 개발 설정, GitHub 기능 사용 가능 여부, skill 목록, 개발자 확인 항목, 단계별 작업, 진행 상황)만 둔다.

- 변경 규칙: 8절 진행 상황은 워크플로 코드가 검증된 작업 결과를 근거로 갱신한다. 워크플로가 생기기 전(0~1단계)에는 대화형 세션에서 사용자 확인을 받고 갱신한다. 그 밖의 절은 사용자의 명시적 승인 후 변경한다(`plan.md` 7.1).

---

## 1. 프로젝트 개요

| 항목 | 값 |
|---|---|
| 적용 순서 | 첫 번째 적용 프로젝트. 이 프로젝트에 먼저 구축하고 생산성과 품질 개선 효과를 측정한 뒤, 다른 프로젝트에 재사용 |
| 저장소 | `kguard/InDiary` (공개, 개인 계정 소유) |
| 프레임워크 | 안드로이드 (Kotlin, Jetpack Compose) |
| 기준 버전 | 1.1.2 (versionCode 5), Google Play 출시 버전 |
| 기준 커밋 | `850c3f86b0c886792c6679ab00d1124b103e721c` |
| 기준 태그 | `baseline-v1.1.2`(`850c3f8`) |
| 빌드 환경 | AGP 8.11.1, Kotlin 2.1.20, Gradle 8.13, minSdk 29, compileSdk 36, targetSdk 36 |
| 모듈 | 12개: `app`, `core:{common, data, database, designsystem, domain, model, network, testing, ui}`, `feature:{memory, person}`. 컨벤션 플러그인 10개(`build-logic`) |

상세 현황은 `00-project-analysis.md`를 따른다.

---

## 2. 도구와 명령

`plan.md` 3절의 계층별로 InDiary에서 쓰는 도구다. "도입 예정"은 아직 저장소에 없는 도구다.

| 계층 | 역할 | 도구 | 상태 |
|---|---|---|---|
| 작업 실행 | 빌드 | Gradle (`./gradlew assembleDebug`: 검토용 debug 빌드·빌드 시간 측정, `./gradlew assembleRelease`, `./gradlew bundleRelease`) | 사용 중 |
| 작업 실행 | 배포 | Fastlane, Google Play Developer API | 도입 예정(7단계) |
| 판정 | 단위 테스트 | JUnit4, kotlin-test, `kotlinx-coroutines-test`. DB 테스트는 Robolectric (ADR-0005) | 사용 중 |
| 판정 | Compose UI 테스트 | Robolectric + Compose UI Test (ADR-0005) | 사용 중 |
| 판정 | 정적 분석 | Detekt | 사용 중 |
| 판정 | 안드로이드 검사 | Android Lint (ADR-0004) | 사용 중 |
| 판정 | 아키텍처 규칙 검사 | Konsist (계층·패키지 import 규칙) | 의존성만 추가됨(규칙 테스트는 1단계 7번 작업) |
| 판정 | 모듈 의존 검사 | Gradle 검사 태스크(외부 플러그인 없이 직접 작성, ADR-0003) | 사용 중(`checkFeatureDependencies`) |
| 판정 | 커버리지 | Kover | 사용 중(하한값은 `quality-standards.md` 13절) |
| 판정 | 검사 실행 | GitHub Actions 워크플로 `.github/workflows/checks.yml` (ADR-0005) | 사용 중(push할 때 실행) |
| 운영 | 오류 수집 | Firebase Crashlytics (Firebase MCP 서버로 조회) | 도입 예정(7단계) |
| 운영 | 기능 비활성화 | Firebase Remote Config | 도입 예정(7단계) |

버전 관리 값(`plan.md` 4.11):

| 항목 | InDiary 값 |
|---|---|
| 빌드 도구 | Gradle, AGP, Kotlin, KSP |
| 플랫폼 버전 설정 | minSdk 29, compileSdk 36, targetSdk 36 |
| 함께 올려야 하는 조합 | Kotlin과 KSP(KSP 버전 `2.1.20-2.0.1`에 Kotlin 버전이 들어 있음), AGP와 Gradle(AGP가 최소 Gradle 버전을 요구함). Compose 컴파일러 플러그인은 Kotlin과 같은 버전 참조(`version.ref = "kotlin"`)를 써서 함께 바뀜. targetSdk와 Robolectric(targetSdk를 지원하는 버전이어야 함). `kotlinx-coroutines-android`와 `kotlinx-coroutines-test`는 같은 버전 참조(`version.ref = "kotlinxCoroutines"`)를 써서 함께 바뀜 |
| 우회 금지 설정 | `tools:overrideLibrary`(라이브러리의 minSdk 요구로 생기는 매니페스트 병합 오류를 무시하는 설정) |

기준 문서와 검사 설정 경로(`plan.md` 7.1):

`plan.md` 7.1의 기준 문서와 검사 설정으로 다루는 InDiary 파일이다. `CLAUDE.md`는 `AGENTS.md`를 불러오는 파일이라 함께 다룬다. AI가 스스로 수정하지 않고, 사용자의 명시적 승인 후 변경한다. 모두 `.claude/settings.json`의 `ask` 규칙으로 보호한다.

| 구분 | 경로 | 내용 |
|---|---|---|
| 에이전트 지침 | `AGENTS.md` | 모든 코딩 Agent가 따르는 지침 |
| Claude Code 지침 진입점 | `CLAUDE.md` | `AGENTS.md` 가져오기 한 줄 |
| Claude Code 권한 설정 | `.claude/settings.json` | 보호 문서와 기준 문서의 `ask` 규칙, 금지 명령(`deny`)과 확인받을 명령(`ask`), Hook 등록 |
| 작업 중 자동 검사 | `.claude/hooks/` | 바뀐 내용을 검사하는 Hook. 이 프로젝트의 값은 `project_values.py` |
| 개발 규칙 | `docs/ai-automation/development-rules.md` | 코드 작성 규칙과 코드 리뷰 항목 |
| 품질 기준 | `docs/ai-automation/quality-standards.md` | 통과해야 하는 검사와 기준값 |
| 테스트 전략 | `docs/ai-automation/test-strategy.md` | 테스트를 만드는 때와 방법, 테스트 도구 |
| 품질 검사 설정 | `config/detekt/` | Detekt 규칙과 모듈별 기존 경고 목록 |
| 품질 검사 설정 | `build.gradle.kts`(루트) | 모듈 의존 검사 태스크, 모듈별 커버리지 합치기와 제외 대상, 커버리지 하한값 |
| 품질 검사 설정 | `build-logic/convention/src/main/kotlin/QualityConventionPlugin.kt` | Detekt와 Kover 적용 |
| 품질 검사 설정 | `build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt` | 앱 모듈에 `kguard.quality` 적용 |
| 품질 검사 설정 | `build-logic/convention/src/main/kotlin/AndroidLibraryConventionPlugin.kt` | 안드로이드 라이브러리 모듈에 `kguard.quality` 적용 |
| 품질 검사 설정 | `build-logic/convention/src/main/kotlin/JvmLibraryConventionPlugin.kt` | JVM 라이브러리 모듈에 `kguard.quality` 적용 |
| 품질 검사 설정 | `build-logic/convention/src/main/kotlin/AndroidRobolectricConventionPlugin.kt` | Robolectric 적용, 화면 테스트가 있는 모듈의 release 단위 테스트를 실행하지 않는 설정 |
| CI 워크플로 | `.github/` | push할 때 검사를 실행하는 워크플로(`workflows/checks.yml`)와 결과를 정리하는 스크립트 |

나머지 기준 문서(요구사항 명세 양식)와 새로 만드는 검사 설정은 만들 때 이 표와 `.claude/settings.json`의 `ask` 규칙에 함께 추가한다.

---

## 3. 측정 도구

`plan.md` 6.1 지표별로 InDiary에서 쓰는 도구와 해당 여부다. 기준선 측정 절차는 `00-baseline.md`를 따른다. 0단계에서는 기기 없이 하는 항목(빌드 시간, 앱 크기)만 측정한다.

| 지표 | 도구 | 비고 |
|---|---|---|
| Cold, Hot, Warm Start | 기준 커밋 adb 측정(선택): `adb shell am start -W`(Cold Start만 `-S` 사용). 6단계부터: Macrobenchmark(`StartupMode`) | 유형별 준비 방법과 명령은 `00-baseline.md` 3.3 |
| Frame Time, Jank | 기준 커밋 adb 측정(선택): `dumpsys gfxinfo`. 6단계부터: Macrobenchmark `FrameTimingMetric` | |
| 메모리 사용량 | `dumpsys meminfo` | |
| 메모리 누수 | LeakCanary | 6단계 |
| 이미지 로딩·디코딩 | Macrobenchmark 또는 Perfetto trace | 기준선 미측정(`00-baseline.md` 3.6) |
| DB 쿼리 시간 | Jetpack Microbenchmark로 Room 쿼리 측정 | 6단계 |
| 네트워크 | 해당 없음 | `core:network` 모듈이 비어 있어 네트워크 기능 없음 |
| 배터리 | 지원 기기가 있을 때 측정 | |
| 앱 크기 | APK·AAB 파일 크기 | 저장소에 서명 설정이 없어 서명 전 크기 |
| 빌드 | gradle-profiler (`docs/ai-automation/metrics/build.scenarios`) | |
| 코드 품질 | Detekt, PMD CPD(중복률, ADR-0004) | |
| 테스트·커버리지 | Gradle 테스트 결과, Kover | |
| UI 시나리오·테스트 데이터 | Maestro 또는 `adb shell input` | 가상 데이터만 사용. 6단계부터 Maestro 시나리오는 GitHub Actions의 에뮬레이터에서 자동 실행(기능 확인용) |
| AI QA | Firebase App Testing agent | 미리보기 기능, 월 200회·실행당 5분 제한 |

진단용(`plan.md` 6.2):

| 지표 | 도구 |
|---|---|
| UI 컴파일러 안정성 리포트 | Compose 컴파일러 리포트 |
| 재구성·생략 횟수 | Android Studio Layout Inspector |
| 성능 trace | Perfetto |

실기기 측정은 기기를 맥에 연결해 측정 스크립트로 실행한다. Play 스토어 버전을 adb로 잴 때는 측정 전용 기기 또는 보조 사용자 프로필을 쓴다(`00-baseline.md` 3.0). 직접 빌드한 APK를 설치하는 측정(Macrobenchmark 등)은 Play 스토어 버전과 서명이 달라, 같은 기기에 Play 스토어 버전이 있으면 보조 프로필에서도 설치되지 않는다. 이때는 측정용 빌드의 applicationId를 운영 앱과 다르게 하거나 측정 전용 기기를 쓴다. 정기 측정에 Firebase Test Lab을 쓸지는 6단계에서 정한다. 실기기를 연결한 self-hosted runner는 보류한다(`plan.md` 6.3). 에뮬레이터 측정값은 성능 판정에 쓰지 않는다.

---

## 4. 병렬 개발 설정

`plan.md` 4.9의 규칙에 InDiary 값을 적용한다.

| 규칙 | InDiary 값 |
|---|---|
| 공통 모듈 | `core:common`, `core:model`, `core:domain`, `core:data`, `core:ui`, `core:designsystem`. feature 컨벤션 플러그인이 이 모듈들을 모든 feature 모듈에 추가하므로, 바꾸면 모든 기능에 영향을 준다. `core:testing`은 모든 feature 모듈의 테스트에 추가되므로, 바꾸면 모든 feature의 테스트에 영향을 준다. `core:database`는 아래 DB 스키마 규칙을 따르고, `core:network`는 비어 있어 제외 |
| feature 간 의존 | `feature:person`이 `feature:memory`에 의존한다. ADR-0001 적용 전까지 `feature:memory` 변경 작업과 `feature:person` 작업은 순차 실행한다 |
| DB 스키마 | `core:database`의 Room 스키마 |
| 빌드 설정 | `build-logic`, `gradle/libs.versions.toml`, `settings.gradle.kts`, `gradle.properties` |
| 동시 빌드 수 | 초기값 2개. `org.gradle.jvmargs=-Xmx2048m`이라 Gradle 데몬 하나의 힙이 최대 2GB이고, 힙 밖 메모리를 추가로 쓴다. Kotlin 컴파일 데몬은 별도 프로세스이며, 따로 설정하지 않으면 Gradle 데몬의 JVM 설정을 이어받는다. 4단계에서 실제 사용량을 측정해 조정 |

Gradle 데몬:

- Gradle 데몬은 worktree마다 반드시 새로 생기지 않는다. Gradle 버전과 JVM 설정이 같고 쉬고 있는 데몬이 있으면 재사용하고, 모든 데몬이 빌드 중일 때만 새로 만든다.
- 세션마다 `GRADLE_USER_HOME`을 바꾸지 않는다. 바꾸면 데몬과 의존성 캐시를 공유하지 못해 빌드가 느려진다.
- `./gradlew --stop`은 같은 Gradle 버전의 데몬을 모두 종료해 다른 세션의 빌드도 멈춘다. 자동화와 Agent 지침에서 쓰지 않는다. 프로세스 일괄 종료(`pkill` 등)도 쓰지 않는다.

GitHub 기능 사용 가능 여부(공개 저장소, 개인 계정 소유 기준):

| 기능 | 사용 가능 | 비고 |
|---|---|---|
| 브랜치 보호 | 가능 | 공개 저장소라 요금제와 관계없이 사용 가능 |
| 병합 전 최신 상태 요구 | 가능 | 브랜치 보호 설정 |
| merge queue | 불가 | 조직 소유 공개 저장소 또는 Enterprise Cloud에서만 제공. 순차 병합으로 대신함 |

---

## 5. Skill

`plan.md` 4.10의 규칙에 따라 Google 공식 Android Skills(`github.com/android/skills`)를 검토한다.

- 설치: 공식 저장소의 커밋을 정해 필요한 skill 폴더만 `.claude/skills/`에 그대로 복사하고, 라이선스 파일과 함께 커밋한다.
- 갱신: 새 커밋의 변경 내용을 검토한 뒤 같은 방법으로 복사하고 별도 PR로 한다.
- 쓰지 않는 방법: `android skills add --all`, Claude Code plugin marketplace로 전체 설치. 둘 다 작업에 필요 없는 skill까지 설치된다.
- 다른 개발자의 `using-android-skills.md` 같은 개인 환경 지침(개인 경로, Gradle 데몬 일괄 종료)은 가져오지 않는다.
- 설치 기록은 `skills.md`에 남긴다.

1단계 검토 후보 영역과 검토 결과(저장소 폴더 기준):

| 영역 | 검토 이유 | 검토 결과(2026-12-28) |
|---|---|---|
| `testing/testing-setup` | 1단계 테스트 환경 구성 | 설치 |
| `jetpack-compose` | UI가 모두 Compose | 설치 안 함. `jetpack-compose-performance`는 6단계에 재검토 |
| `navigation` | Navigation 설정 정리(사용하지 않는 Fragment 관련 의존 제거) | 설치 안 함. Navigation 3 전환용과 뒤로 가기 처리용이라 Fragment 의존 제거와 무관 |
| `performance` | 6단계 성능 측정 | 설치 안 함. 6단계에 재검토 |
| `play` | 7단계 배포 | 설치 안 함. `play-policy-insights`는 7단계에 재검토 |
| `build-system/agp/agp-9-upgrade` | 이후 AGP 업그레이드 작업 | 설치 안 함. AGP 9로 올릴 때 재검토 |

---

## 6. 개발자 확인 항목

`plan.md` 4.3 검토 자료의 "직접 확인해야 하는 기능"에 쓰는 InDiary 항목이다. 변경과 관련된 항목만 검토 자료에 넣는다.

| 대상 | 직접 확인 |
|---|---|
| 사람·추억 기록 | 추가, 수정, 삭제(삭제 확인 다이얼로그 포함) |
| 사진 | 사진 선택, 첨부, 목록·상세 화면 표시 |
| 사람 상세 화면 | 추억 탭 목록 표시, 카드 클릭·밀기 동작 |
| 권한 | 앱이 권한을 요청하는 기능이면 요청 화면과 거부했을 때 동작 |
| DB 마이그레이션 | DB 업데이트 테스트의 결과와, 마이그레이션에 쓴 SQL이 최소 지원 OS에서 지원되는지 확인한 결과(`test-strategy.md` 14절)를 보고 승인 |
| 백업 | `allowBackup="true"` 상태에서 백업·복원 후 데이터 유지(백업 관련 설정을 바꿀 때) |

검토용 빌드 설치:

- 지금 debug 빌드는 운영 앱과 applicationId(`com.kguard.indiary`)가 같고 서명 키가 다르다. 그래서 Play 스토어 버전이 설치된 기기에는 설치되지 않는다. 설치하려고 기존 앱을 지우면 기기의 InDiary 기록이 모두 사라진다.
- 1단계에서 debug 빌드에 `applicationIdSuffix`를 추가해 운영 앱과 함께 설치되게 한다. 그 전까지 검토용 빌드는 InDiary가 설치되어 있지 않은 기기, 또는 기존 앱을 지워도 되는 기기에만 설치한다. 패키지 서명은 기기의 모든 사용자에게 같이 적용되므로, 보조 사용자 프로필로는 피할 수 없다.

코드 리뷰 항목은 `development-rules.md` 4절과 15절에 있다.

---

## 7. 단계별 작업

### 0단계

| 작업 | 문서 |
|---|---|
| 현황 분석 | `00-project-analysis.md` |
| 기준선 측정 | `00-baseline.md` |
| feature 간 의존 결정 | `docs/adr/0001-feature-dependency-rule.md` |

### 1단계 작업 순서

1. **AI 실행 환경**: `AGENTS.md`, `CLAUDE.md`(`@AGENTS.md` 한 줄), `.claude/settings.json` 권한 설정. `plan.md` 7.1 "적용 방법"에 따라 보호 파일에 `Edit(경로)` 형식의 `ask` 규칙을 넣고, 기준 문서와 검사 설정 파일의 실제 경로를 이 문서에 기록한다.
2. **빌드 확인**: 기준 커밋에서 Claude Code로 debug·release 빌드와 기존 테스트 실행이 되는지 확인한다.
3. **품질 도구 도입**: Detekt, Konsist, 모듈 의존 검사, Kover를 추가한다. 기준 커밋을 별도 worktree에서 도구 설정만 적용해 측정하고 `00-baseline.md`에 추가한다(`00-baseline.md` 3.6).
4. **공식 skill, 공통 규칙과 기준**: 다음 순서로 진행한다.
   1. 공식 skill 검토·도입: 5절 후보를 검토하고 필요한 것만 설치해 `skills.md`에 기록한다.
   2. 개발 규칙: `docs/ai-automation/development-rules.md`에 정한다. 코드 리뷰 항목을 포함한다(6절).
   3. 품질 기준: `docs/ai-automation/quality-standards.md`에 정한다. ADR-0003에서 정하지 않은 Detekt 기준선(baseline)과 검사 기준값, 커버리지 기준값과 생성 코드 제외 여부, Android Lint 사용 여부, 중복률 측정 도구를 포함한다. Detekt나 Kover 설정을 바꾸면 기준 커밋을 새 설정으로 다시 측정해 별도 기준선으로 추가한다(`plan.md` 6.4).
   4. Hooks: 개발 규칙과 품질 기준에서 자동으로 확인할 항목을 정하고 Claude Code hook으로 만든다.
5. **회귀 테스트**: 먼저 테스트 전략을 `docs/ai-automation/test-strategy.md`에 정한다. 그다음 ADR-0001로 바뀌는 화면(`PersonDetailScreen`, `MemoryMainScreen`)의 Robolectric Compose UI 테스트, 두 화면의 ViewModel 테스트, domain·data 테스트, DB 업데이트 테스트를 작성한다. 테스트 목록과 결과는 `docs/ai-automation/01-regression-tests.md`에 적는다. 테스트는 이 작업에서 만드는 GitHub Actions 워크플로로 실행한다(ADR-0005). 리팩터링 전에 통과해야 한다. 테스트를 갖춘 뒤 커버리지를 측정해 하한값을 정한다(`quality-standards.md` 4절).
6. **사용하지 않는 설정 제거와 정리**: viewBinding, dataBinding, Safe Args 플러그인, navigation-fragment·ui, feature 컨벤션의 livedata, `libs.versions.toml`에서 쓰지 않는 항목(`androidx.metrics`, `android-tools-common`)을 하나씩 제거하며 빌드와 회귀 테스트 통과를 확인한다. `00-project-analysis.md` 6절의 나머지 1단계 항목(빈 `core:network`와 등록되지 않은 `core/core` 정리 여부 결정, `.gitignore`에 `.DS_Store` 추가, `READ_MEDIA_AUDIO` 사용처 확인)과 debug 빌드 `applicationIdSuffix` 추가(6절)도 이 단계에서 처리한다. 이 중 1~2개는 개발자가 자동화 없이 직접 진행하고 `00-baseline.md` 3.7에 기록한다. 어떤 항목으로 할지는 이 작업을 시작할 때 정한다.
7. **ADR-0001 적용**: `MemoryMainScreen`의 목록 부분과 `MemoryDeleteDialog`를 해당 테스트와 함께 `core:ui`로 옮기고 `feature:person` → `feature:memory` 의존을 제거한다. Konsist와 모듈 의존 검사로 규칙을 고정한다. Konsist 테스트가 Gradle의 최신 상태 판단(up-to-date)으로 생략되지 않게 할 방법도 정한다(ADR-0003).
8. **비교 측정**: 먼저 측정 기록 형식을 통일한다(`plan.md` 6.6). `make-records.py`에 고정된 버전과 기준선 구분을 측정 대상에 맞게 기록하도록 고친다. `measure-quality.sh`는 앱 코드가 아닌 `core:testing`을 경고 수, 복잡도, 중복률에서 빼고, 맥이 아닌 GitHub Actions에서도 실행되도록 고친다. 그다음 기준선에서 측정한 항목을 같은 절차로 측정해 비교하고 기록한다. 실기기 항목은 기준 커밋을 측정한 경우에만 비교한다. ADR-0001 변경 전후 빌드 시간과 테스트 결과 비교도 함께 기록한다.

### 7단계 복구 수단

| `plan.md` 복구 정책 | InDiary 수단 |
|---|---|
| 단계적 배포 | Google Play 단계적 출시 |
| 오류율 감시 | Firebase Crashlytics |
| 배포 중단 | Google Play Developer API로 단계적 출시 중단 |
| 기능 비활성화 | Firebase Remote Config |

2~6, 8단계의 InDiary 작업은 해당 단계를 시작할 때 사용자 승인을 받아 이 절에 추가한다.

---

## 8. 진행 상황

| 단계 | 상태 | 내용 |
|---|---|---|
| 0 | 완료 | 문서 5개(`plan.md`, `project.md`, `00-project-analysis.md`, `00-baseline.md`, ADR-0001) 저장소 반영, 기준 태그 `baseline-v1.1.2`(`850c3f8`) 생성, 기기 없이 하는 기준선 측정 완료(빌드 시간은 워밍업 10회 run1 채택, 앱 크기). 실기기 항목은 6단계에서 기준 커밋 측정 |
| 1 | 진행 중 | 1번 작업(AI 실행 환경) 완료: `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, 기준 문서와 검사 설정 경로 기록. 2번 작업(빌드 확인) 완료: `assembleDebug`, `assembleRelease`, `bundleRelease`, `testDebugUnitTest`, `:core:model:test` 실행 성공. `connectedDebugAndroidTest`는 이번 확인에서 제외해 실행하지 않음. 기준 커밋(`850c3f8`) 대신 `main`(`2a5605a`)에서 실행했고, 두 커밋의 차이는 `docs/`, `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`과 Room 스키마 `6.json`뿐. 3번 작업(품질 도구 도입) 완료: Detekt, Konsist, 모듈 의존 검사, Kover 추가(ADR-0003), 검사 설정 경로 기록, 기준 커밋 측정(정적 분석 경고 213개, 순환 복잡도 합계 306, 라인 커버리지 0%, `00-baseline.md` 4절). 4번 작업(공식 skill, 공통 규칙과 기준) 완료: `testing-setup` skill 설치(`skills.md`), 개발 규칙 `development-rules.md`(코드 리뷰 항목 포함), 품질 기준 `quality-standards.md`, 검사 설정과 ADR-0004 추가, 기준 커밋을 새 설정으로 다시 측정(정적 분석 경고 124개, 순환 복잡도 합계 306, 라인 커버리지 0%, 중복률 12.06%, `00-baseline.md` 4절), 작업 중 자동 검사 Hook(`.claude/hooks/`, `quality-standards.md` 14절)과 금지 명령·확인받을 명령 권한 규칙 추가, Claude Code에서 Hook이 자동으로 실행되는 것 확인. 5번 작업(회귀 테스트) 완료: 테스트 전략 `test-strategy.md`, ADR-0005, 회귀 테스트 64개와 `core:testing` 모듈, GitHub Actions 워크플로 `.github/workflows/checks.yml` 추가. 앱 코드를 74곳에서 틀리게 바꿔 테스트 64개가 모두 잘못을 찾는 것 확인. 줄 커버리지 0% → 28.4%(`01-regression-tests.md` 3절), 하한값 28%. 정적 분석을 GitHub Actions에서 실행하므로 Hook에서 Detekt를 뺌 |
| 2~8 | 시작 전 | |
