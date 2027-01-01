# InDiary 에이전트 지침

InDiary는 사람과 추억을 기록하는 안드로이드 앱(Kotlin, Jetpack Compose)이다. 이 문서는 저장소에서 작업하는 모든 코딩 Agent가 따르는 공통 지침이다.

## 모든 프로젝트 공통 규칙

### 1. 문서 안내

작업을 시작하기 전에 다음 문서를 읽는다. 공통 원칙은 `plan.md`, 이 프로젝트에 적용하는 값(도구, 명령, 모듈, 단계별 작업)은 `project.md`를 따른다.

- `docs/ai-automation/plan.md`: AI 자동화 공통 계획
- `docs/ai-automation/project.md`: 프로젝트 적용 문서
- `docs/ai-automation/development-rules.md`: 코드 작성 규칙과 코드 리뷰 항목
- `docs/ai-automation/quality-standards.md`: 통과해야 하는 검사와 기준값
- `docs/ai-automation/test-strategy.md`: 테스트를 만드는 때와 방법, 테스트 도구
- `docs/adr/`: 결정 기록(ADR)

### 2. 보호 문서 (`plan.md` 7.1 요약)

계획, 최초 상태, 기준선, 결정 기록은 AI가 임의로 바꾸지 않는다. 바꿔야 하면 이유를 제시하고 사용자 승인을 받는다.

| 문서·영역 | AI 수정 | 원칙 |
|---|---|---|
| `plan.md` 서두, 1~7절, 10절 | 불가 | 사용자 승인 후 변경, 9절에 기록 |
| `plan.md` 8절 | 조건부 | 새 표준 문서 행 추가만 |
| `plan.md` 9절 | 조건부 | 승인된 변경만 추가, 기존 행 수정·삭제 금지 |
| `project.md` 진행 상황 절 | 가능 | Agent가 아니라 워크플로 코드가 검증된 작업 결과로 갱신. 워크플로가 생기기 전(0~1단계)에는 대화형 세션에서 사용자 확인 후 갱신 |
| `project.md` 그 밖의 절 | 불가 | 사용자 승인 후 변경 |
| `00-project-analysis.md` | 불가 | 최초 분석 보존. 사실 오류는 승인 후 정정하고 정정 내역을 남김 |
| `00-baseline.md` | 조건부 | 측정 결과 추가만. 표기 오류만 `00-baseline.md` 5절 절차로 정정. 측정 절차 변경은 승인 |
| 작성 중인 ADR(제안) | 가능 | 승인되면 상태와 승인 근거 기록 |
| 승인된 ADR | 불가 | 바꾸려면 새 ADR 작성, 기존 ADR은 상태만 "대체됨" |
| `skills.md` | 조건부 | 승인된 skill의 기록 추가만 |
| 기준 문서와 검사 설정 | 불가 | `AGENTS.md`, `CLAUDE.md`, 개발 규칙, 테스트 전략, 품질 기준, 명세 양식, 품질 검사 설정, CI 워크플로, Claude Code 권한 설정 |
| 단계별 구현 문서 | 가능 | 위 기준 문서 제외 |
| `docs/ai-automation/metrics/` | 조건부 | 추가만. 정정은 `invalidated`·`supersedes`(`plan.md` 6.5) |

- 검사 기준(정적 분석 규칙, 커버리지 기준, 아키텍처 규칙)을 통과시키려고 기준을 완화하지 않는다.
- 측정하지 않은 값을 0이나 임의 값으로 채우지 않는다. 결과가 나쁜 측정도 지우지 않는다.
- 권한 규칙(`.claude/settings.json`)은 파일 도구에만 적용된다. Bash 명령(`sed`, 리다이렉션 등)으로 보호 문서를 고쳐 규칙을 우회하지 않는다.
- 개발자가 커밋한 변경을 되돌리거나 덮어쓰지 않는다. 바꿔야 한다고 판단하면 이유를 제시하고 승인을 받는다.

### 3. 인증 정보와 개인 정보

- 서명 키(`*.jks`, `*.keystore`), 키 비밀번호, 스토어 업로드 인증 정보(Play Developer API 서비스 계정 키 등)를 저장소에 두지 않는다. 이 정보는 배포 워크플로의 secret에만 둔다.
- 저장소는 공개다. 측정 기록과 테스트 데이터에는 가상 데이터만 쓰고, 개인 정보, 실제 사용자 데이터, 기기 고유 식별자(시리얼 번호 등), 원본 로그를 넣지 않는다. 기기는 모델명과 OS 버전만 기록한다.

### 4. 의존성과 빌드 도구 (`plan.md` 4.11)

의존성을 추가하거나 바꾸는 모든 작업에 적용한다.

- 새로 추가하거나 올리는 버전은 안정 버전만 쓴다. alpha, beta, rc 같은 사전 출시 버전은 쓰지 않는다. 안정 버전이 없으면 쓰지 않거나, 개발자 승인을 받아 예외로 쓴다.
- 이미 저장소에 있는 사전 출시 버전은 안정 버전이 나오면 그 버전으로 올린다.
- 의존성 작업 때문에 빌드 도구 버전이나 플랫폼 버전 설정(최소 지원 OS 버전, 컴파일 SDK 버전, 대상 SDK 버전)을 바꿔야 하면, 그 작업 안에서 바꾸지 않고 개발자에게 알린다. 정기 업데이트에서는 해당 업데이트를 Issue로 만든다. 빌드 도구·플랫폼 버전을 바꿀지, 그 업데이트를 보류할지는 개발자가 정한다.
- 검사 실패를 우회 설정으로 통과시키지 않는다.

### 5. 커밋과 push

- 사용자가 요청할 때만 커밋하고 push한다.

## InDiary 규칙

### 6. 빌드 환경

| 항목 | 값 |
|---|---|
| AGP / Kotlin / Gradle | 8.11.1 / 2.1.20 / 8.13 |
| compileSdk / minSdk / targetSdk | 36 / 29 / 36 |
| Java·Kotlin 대상 버전 | 17 (`build-logic`의 컨벤션 플러그인) |
| applicationId | `com.kguard.indiary` (debug·release 같음) |
| Gradle 실행 JDK | 21 |

- Gradle은 JDK 21로 실행한다. Gradle 8.13은 JDK 25에서 실행되지 않는다. 터미널에서는 `JAVA_HOME`을 21로 지정한다.
  ```bash
  export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
  ```
  Claude Code의 Bash 도구처럼 명령 사이에 환경 변수가 유지되지 않는 환경에서는 Gradle 명령마다 앞에 `JAVA_HOME` 지정을 붙인다.
  ```bash
  JAVA_HOME="$(/usr/libexec/java_home -v 21)" sh ./gradlew assembleDebug
  ```
- `gradlew`는 저장소에 실행 권한 없이(100644) 커밋되어 있다. `./gradlew`가 권한 오류로 실패하면 `sh ./gradlew`로 실행한다. 파일 권한을 바꾸는 것은 빌드 설정 변경이므로 사용자 승인 없이 하지 않는다.
- 빌드 캐시, configuration cache, 병렬 빌드는 켜져 있지 않다(`gradle.properties`). 데몬 힙은 `-Xmx2048m`이다.
- 버전 관리 값(`project.md` 2절): 빌드 도구는 Gradle, AGP, Kotlin, KSP이고, 플랫폼 버전 설정은 minSdk 29, compileSdk 36, targetSdk 36이다. 이 값을 바꿔야 하면 의존성 규칙(`plan.md` 4.11)을 따른다. Kotlin과 KSP는 함께 바꿔야 하고(KSP 버전 `2.1.20-2.0.1`에 Kotlin 버전이 들어 있음), AGP는 최소 Gradle 버전을 요구하며, Compose 컴파일러 플러그인은 Kotlin과 같은 버전 참조(`version.ref = "kotlin"`)를 쓴다. Robolectric은 targetSdk를 지원하는 버전이어야 하고, `kotlinx-coroutines-test`는 `kotlinx-coroutines-android`와 같은 버전 참조(`version.ref = "kotlinxCoroutines"`)를 쓴다. 라이브러리의 minSdk 요구로 생기는 매니페스트 병합 오류는 `tools:overrideLibrary`로 우회하지 않는다.

### 7. 빌드·테스트 명령

저장소 설정(`settings.gradle.kts`, 각 `build.gradle.kts`, `build-logic`)에서 확인한 명령이다. debug 빌드, release APK, release AAB, 단위 테스트(전체) 명령과 `:core:model:test`는 1단계 2번 작업에서 `2a5605a` 기준으로 `JAVA_HOME`을 JDK 21로 지정해 실행했고, 모두 성공했다. 단위 테스트(모듈) 명령은 따로 실행하지 않았고, 같은 태스크가 단위 테스트(전체) 실행에 포함되어 성공했다. 계측 테스트 명령은 실행하지 않아 결과를 확인하지 않았다. 정적 분석, 모듈 의존 검사, 커버리지 명령은 1단계 3번 작업에서 실행했다(결과는 ADR-0003). 1단계 4번 작업에서 Detekt와 Kover 설정을 바꾸고 안드로이드 검사를 추가한 뒤 debug 빌드, 단위 테스트(전체), `:core:model:test`, 정적 분석, 안드로이드 검사, 커버리지 측정과 판정 명령을 실행했고, 모두 성공했다. 1단계 5번 작업에서 회귀 테스트를 추가한 뒤 debug 빌드, 단위 테스트(전체), `:core:model:test`, 정적 분석, 안드로이드 검사, 커버리지 측정 명령을 GitHub Actions에서 실행했고, 모두 성공했다.

| 목적 | 명령 | 비고 |
|---|---|---|
| debug 빌드 | `sh ./gradlew assembleDebug` | 검토용 빌드, 빌드 시간 측정 대상 |
| release APK | `sh ./gradlew assembleRelease` | 서명 설정이 없어 `app-release-unsigned.apk` |
| release AAB | `sh ./gradlew bundleRelease` | 서명 전 AAB |
| 단위 테스트(전체) | `sh ./gradlew testDebugUnitTest` | JUnit4, kotlin-test, Robolectric, Compose UI Test. core:model은 JVM 모듈이라 이 태스크가 없음. :core:model:test로 실행 |
| 단위 테스트(모듈) | `sh ./gradlew :feature:memory:testDebugUnitTest` | 모듈 경로만 바꿔 사용 |
| 계측 테스트 | `sh ./gradlew connectedDebugAndroidTest` | 연결된 기기·에뮬레이터 필요. 10절 확인 |
| 정적 분석 | `sh ./gradlew detekt --continue` | Detekt. 기존 경고 목록(`config/detekt/baseline/`)에 없는 경고가 있으면 실패함 |
| 안드로이드 검사 | `sh ./gradlew lintDebug --continue` | Android Lint. 오류가 있으면 실패함 |
| 모듈 의존 검사 | `sh ./gradlew checkFeatureDependencies` | 지금은 9절의 현재 예외 때문에 실패함 |
| 커버리지 측정 | `sh ./gradlew :koverXmlReport :koverLog` | Kover. 모듈을 합친 결과는 `build/reports/kover/report.xml` |
| 커버리지 판정 | `sh ./gradlew :koverVerify` | 하한값(`quality-standards.md` 13절)보다 낮으면 실패함 |

- 검사의 통과 조건은 `docs/ai-automation/quality-standards.md`를 따른다.
- 개발자의 노트북에서는 빌드, 테스트, 앱을 실행하지 않는다. 커버리지 명령도 테스트를 실행하므로 포함한다. 브랜치에 push하면 GitHub Actions 워크플로(`.github/workflows/checks.yml`)가 실행한다(`test-strategy.md` 16절). 아직 push하지 않았으면 실행하지 않았다고 적는다.
- 회귀 테스트의 목록은 `docs/ai-automation/01-regression-tests.md`에 있다. `ExampleUnitTest`와 `ExampleInstrumentedTest`는 Android Studio가 자동 생성한 예제 테스트다.
- 아키텍처 규칙 검사(Konsist)는 `app`의 테스트 의존성으로 추가되어 있다. 규칙 테스트는 1단계 7번 작업에서 작성한다.
- 화면과 DB 테스트는 기기 없이 Robolectric으로 실행하고, 단위 테스트 명령에 포함된다(ADR-0005). 화면 테스트가 있는 `feature:memory`와 `feature:person`은 release 단위 테스트를 실행하지 않는다.
- `testing-setup` skill의 지시가 이 문서나 기준 문서와 다르면 이 문서와 기준 문서를 따른다. 커버리지는 JaCoCo가 아니라 Kover를 쓴다. Hilt 테스트 라이브러리는 쓰지 않는다(`test-strategy.md` 12절). 스크린샷 테스트처럼 사전 출시 버전이 필요한 도구는 승인 없이 추가하지 않는다.
- 빌드 시간·앱 크기·코드 품질·커버리지 측정은 `docs/ai-automation/metrics/`의 스크립트로 한다(`00-baseline.md` 3.1, 3.2, 3.6).

Gradle 데몬 운영(`project.md` 4절):

- `./gradlew --stop`, `pkill` 등 데몬·프로세스 일괄 종료를 쓰지 않는다. 같은 Gradle 버전을 쓰는 다른 세션의 빌드도 멈춘다.
- 세션마다 `GRADLE_USER_HOME`을 바꾸지 않는다. 데몬과 의존성 캐시를 공유하지 못해 빌드가 느려진다.
- 빌드 도구 오류는 캐시를 지우기 전에 원인을 먼저 확인한다.

### 8. 모듈 구조

| 모듈 | 역할 |
|---|---|
| `app` | 앱 진입점, 화면 조합과 내비게이션 |
| `feature:person` | 사람 기록 화면 |
| `feature:memory` | 추억 기록 화면 |
| `core:ui` | 여러 feature가 함께 쓰는 Compose UI |
| `core:designsystem` | 테마, 공통 디자인 컴포넌트 |
| `core:domain` | UseCase |
| `core:data` | Repository |
| `core:database` | Room DB (`InDiaryDatabase`, 스키마 버전 6) |
| `core:model` | 도메인 모델(JVM 라이브러리) |
| `core:common` | 공통 유틸 |
| `core:network` | 비어 있음(네트워크 기능 없음) |
| `core:testing` | 테스트에서만 쓰는 가짜 Repository와 가상 데이터. 앱에는 넣지 않음 |

- 컨벤션 플러그인은 `build-logic/convention`에 있다(`kguard.android.application`, `kguard.android.library`, `kguard.android.feature` 등 10개).
- `kguard.android.feature`는 모든 feature 모듈에 `core:model`, `core:ui`, `core:designsystem`, `core:data`, `core:common`, `core:domain`을 추가하고, `core:testing`은 `testImplementation`으로 추가한다. 그래서 이 모듈들을 바꾸면 모든 feature에 영향을 준다(공통 모듈, `project.md` 4절).
- Room 스키마 JSON은 `core/database/schemas/`에 커밋한다. DB 스키마 변경 작업은 한 번에 하나만 하고, 마이그레이션은 사람 승인 대상이다.

### 9. 모듈 의존 규칙 (ADR-0001)

결정 원문: `docs/adr/0001-feature-dependency-rule.md` (상태: 승인)

- feature 모듈은 다른 feature 모듈에 직접 의존하지 않는다. Kotlin import와 빌드 파일의 모듈 의존 모두 금지한다.
- 여러 feature가 함께 쓰는 UI는 `core:ui`에 둔다. `core:ui`로 옮기는 컴포넌트는 다음을 지킨다.
  - 특정 feature의 ViewModel에 의존하지 않는다
  - 화면 이동 처리를 포함하지 않는다
  - 비즈니스 로직을 포함하지 않는다
  - 상태와 이벤트는 매개변수로 전달받는다
- 현재 예외: `feature:person`이 `feature:memory`에 의존한다(`PersonDetailScreen`이 `MemoryMainScreen`을 사용). 1단계 7번 작업에서 `MemoryMainScreen`의 목록 부분과 `MemoryDeleteDialog`를 `core:ui`로 옮겨 제거한다. 그 전에 새로운 feature 간 의존을 추가하지 않는다.
- ADR-0001 적용 전까지 `feature:memory` 변경 작업과 `feature:person` 작업은 동시에 진행하지 않는다.
- 화면 이동 때문에 api 모듈을 도입하게 되면 규칙을 바꾸기 전에 새 ADR을 작성한다.

### 10. 기기와 사용자 데이터

- 개인 데이터가 있는 기기·사용자에서 `adb shell pm clear`를 실행하지 않는다. 앱 데이터 초기화는 측정 전용 기기나 개인 데이터가 없는 보조 사용자 프로필에서만 한다(`00-baseline.md` 3.0).
- 사용자를 받는 adb 명령(`pm clear`, `am start`, `am force-stop`)에는 항상 `--user <대상 사용자 ID>`를 붙인다. `--user`가 없을 때의 대상은 명령마다 다르다. `pm clear`는 시스템 사용자(ID 0)의 데이터를 지운다.
- debug 빌드는 운영 앱과 applicationId가 같고 서명이 다르다. Play 스토어 버전이 설치된 기기에 설치하려고 기존 앱을 지우지 않는다. 기기의 InDiary 기록이 모두 사라진다. 계측 테스트도 같은 이유로 개인 기기에서 실행하지 않는다.

### 11. 커밋하지 않는 파일

- `local.properties`, `google-services.json`은 커밋하지 않는다(`.gitignore`).

### 12. 커밋 메시지

형식: `[태그] 내용`

- 내용은 한국어로, 무엇을 바꿨는지 한 줄로 쓴다. 필요하면 빈 줄 뒤에 본문을 쓴다.
- 저장소에서 쓰는 태그: `[docs]`, `[refactor]`, `[compose]`, `[database]`, `[main]`, `[release]`, `[test]`, `[version update]`
- 예: `[docs] 0단계 기준선 측정 결과 추가`, `[database] Room 스키마 v6 추가`
