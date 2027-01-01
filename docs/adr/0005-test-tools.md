# ADR-0005: 테스트 도구, DB 테스트 방법, 실행 위치

- 상태: 승인
- 날짜: 2026-12-31
- 승인 근거: 2027-01-02 개발자 승인
- 변경 규칙: 승인된 ADR의 결정 내용은 수정하지 않는다. 결정을 바꾸려면 새 ADR을 작성하고, 이 문서의 상태만 "대체됨(ADR 번호)"으로 바꾼다(`plan.md` 7.1)

## 배경

- 1단계 7번 작업에서 `PersonDetailScreen`과 `MemoryMainScreen`의 구조를 바꾼다. ADR-0001은 그 전에 핵심 기능 회귀 테스트를 먼저 작성하도록 정했는데, 저장소에는 자동 생성된 예제 테스트뿐이다(`00-project-analysis.md` 3절). 구조를 바꾼 뒤에도 기존 동작이 그대로인지 확인하려고 테스트 도구를 도입한다.
- `project.md` 2절에서 화면 테스트 도구를 Robolectric과 Compose UI Test로 정했다. 버전, DB 테스트 방법, 의존성을 대체하는 방법은 정하지 않았다.
- 개인 기기에서 계측 테스트를 실행하지 않는다(`AGENTS.md` 10절). 자동화는 실기기 없이 동작한다(`plan.md` 6.3).
- 개발자의 노트북에서는 성능 때문에 테스트, 빌드, 앱을 실행하지 않는다(2026-12-31 개발자 지시). 병합 전에 자동으로 실행하는 CI는 2단계에서 만들기로 되어 있어(`quality-standards.md` 11절), 1단계에서 테스트를 실행할 곳이 없다.
- `DatabaseModule`에 `fallbackToDestructiveMigration`이 설정되어 있어, 마이그레이션 없이 DB 버전을 올리면 사용자의 기록이 삭제된다(`development-rules.md` 14절).
- InDiary의 Kotlin은 2.1.20이다. Kotlin 2.4.21에 의존하는 Konsist 0.18.1은 테스트 컴파일에 실패했다(ADR-0003).

## 도구별 개념과 동작 원리

### 화면과 DB: Robolectric

- 기기나 에뮬레이터 없이 JVM에서 안드로이드 코드를 실행하는 단위 테스트 프레임워크다.
- 단위 테스트에 기본으로 쓰이는 `android.jar`에는 함수의 선언만 있어 호출하면 예외가 난다. Robolectric은 안드로이드 소스로 만든 OS 버전별 `android-all` 파일을 내려받아, 실제 프레임워크 코드를 실행한다.
- 기기에만 있는 부분(시스템 서비스, 네이티브 함수)은 Robolectric이 만든 대체 클래스(Shadow)가 대신 동작한다. 그래서 그 부분의 동작은 기기와 다를 수 있다. SQLite는 예외로, 기본 설정에서 AOSP의 네이티브 코드를 실행한다.

### 화면: Compose UI Test

- Compose가 화면의 요소마다 만드는 의미 정보(문자열, 설명, 역할, 할 수 있는 동작)의 트리에서 요소를 찾고, 누르기와 밀기를 입력하고, 상태를 확인한다.
- 확인하거나 입력하기 전에 화면이 바뀌지 않는 상태가 될 때까지 기다린다. 애니메이션은 실제 시간이 아니라 테스트용 시계로 진행한다.

### 코루틴: `kotlinx-coroutines-test`

- `runTest`는 코루틴 테스트를 실행하면서 `delay`를 실제로 기다리지 않고 건너뛴다.
- `Dispatchers.setMain`은 `Dispatchers.Main`을 테스트용으로 바꾼다. `viewModelScope`가 `Dispatchers.Main`을 쓰므로 JVM에서 ViewModel을 테스트할 때 필요하다.

### DB 업데이트: Room의 스키마 JSON

- Room은 DB 버전마다 테이블을 만드는 SQL을 JSON 파일로 저장한다(`core/database/schemas`). 이 SQL로 이전 버전의 DB 파일을 만들 수 있다.

### 실행 위치: GitHub Actions

- 저장소에 커밋한 YAML 파일(워크플로)에 적은 작업을 GitHub의 가상 머신(runner)에서 실행하는 기능이다. push 같은 이벤트가 생기거나 직접 실행을 누르면 시작한다.
- 작업(job)마다 새로 만든 가상 머신에서 실행하므로 이전 실행의 파일이 남지 않는다. 결과와 로그는 GitHub의 Actions 화면에서 본다.
- 공개 저장소에서는 GitHub이 제공하는 기본 runner가 무료다. 대신 실행 기록과 로그를 누구나 볼 수 있다.

## 검토한 대안

| 항목 | 대안 | 확인한 내용 | 판단 |
|---|---|---|---|
| Robolectric 버전 | 4.18.1 | 가장 최근 안정 버전(2026-11-18). SDK 36을 지원하고 이때 Java 21이 필요하다. 의존하는 TestParameterInjector 1.25의 `pom.xml`에 `kotlin-stdlib` 2.2.20이 있다. Kotlin 2.1.20 컴파일러로 `kotlin-stdlib` 2.2.20을 쓰는 코드를 컴파일하고 실행했더니 성공했다(같은 방법에서 2.4.21은 실패). Robolectric 자체는 아직 실행하지 않았다 | 선택. 첫 테스트로 컴파일을 확인한다 |
| Robolectric 버전 | 4.16.1 | SDK 36을 지원하고 이때 Java 21이 필요하다. 의존하는 TestParameterInjector 1.18의 `pom.xml`에는 Kotlin 의존이 없다 | 4.18.1이 컴파일되지 않으면 쓴다 |
| DB 테스트 | Robolectric | 기기 없이 실행한다. 기본 SQLite는 AOSP의 네이티브 코드다. Room 공식 문서는 Robolectric을 권하지 않는다 | 선택 |
| DB 테스트 | 기기나 에뮬레이터 | Room 공식 문서와 `testing-setup` skill이 권하는 방법이다. 개인 기기에서 실행하지 않고, 에뮬레이터 자동 실행은 6단계에 있다 | 제외 |
| DB 테스트 | Room KMP의 JVM 테스트 | Room 공식 문서가 Robolectric 대신 권하는 방법이다. 안드로이드 라이브러리인 `core:database`에 JVM 타깃을 추가하는 구조 변경이 필요하다 | 제외 |
| Repository 테스트 | 메모리 DB에 저장하고 다시 읽음 | DAO의 SQL, Room 타입 변환, 외래 키까지 함께 실행된다 | 선택 |
| Repository 테스트 | DAO를 가짜 구현으로 대체 | Android 공식 문서는 Repository 테스트에서 DB를 대체할 수 있다고 안내한다. 대체하면 위 세 가지가 실행되지 않아, 저장한 값을 그대로 읽는지 확인할 수 없다 | 제외 |
| DB 업데이트 테스트 | 스키마 JSON으로 이전 DB 파일을 만들어 앱의 DB 생성 코드로 엶 | 앱에 마이그레이션을 등록하지 않아 기록이 삭제되는 경우도 찾는다. 버전 6의 스키마 JSON으로 만든 SQLite DB에 사람과 추억을 저장하고 읽는 것까지 확인했다 | 선택 |
| DB 업데이트 테스트 | Room의 `MigrationTestHelper` | 스키마가 맞는지는 검사하지만 데이터 유지는 테스트에서 따로 확인해야 한다. 마이그레이션을 테스트에서 넣어 주므로 앱에 등록했는지는 알 수 없다 | 제외 |
| 화면 테스트용 액티비티(`ui-test-manifest`) | debug에만 추가하고 release 단위 테스트는 실행하지 않음 | debug에만 추가하는 것은 공식 문서의 방법이다. Kover의 커버리지 명령(`:koverXmlReport`, `:koverLog`)은 debug와 release의 단위 테스트를 모두 실행하므로, 이 액티비티가 없는 release에서는 `createComposeRule`을 쓰는 화면 테스트를 실행할 수 없다. 같은 테스트가 debug에서 실행된다. 테스트를 실행하지 않게 하는 설정이라 승인이 필요하며(`quality-standards.md` 5절), 이 ADR의 승인에 포함한다. 테스트 검사 명령도 debug만 실행한다(`quality-standards.md` 11절) | 선택 |
| 화면 테스트용 액티비티(`ui-test-manifest`) | release에도 추가 | 다른 앱이 열 수 있는(`exported="true"`) 테스트용 액티비티가 출시하는 앱에 들어간다 | 제외 |
| 화면 테스트용 액티비티(`ui-test-manifest`) | debug에만 추가하고 Kover에서만 release 단위 테스트를 뺌 | Kover의 `disabledForTestTasks`에 적은 테스트는 커버리지 명령이 실행하지 않는다. 그러나 release 단위 테스트를 직접 실행하면 화면 테스트가 여전히 실패한다 | 제외 |
| 의존성 대체 | 가짜 구현 | Android 공식 문서가 권하는 방법이다. 라이브러리를 추가하지 않는다 | 선택 |
| 의존성 대체 | MockK | `testing-setup` skill은 꼭 필요할 때만 설치하라고 한다 | 제외 |
| 실행 위치 | GitHub Actions의 `ubuntu-24.04` | `plan.md` 6.3에서 빌드, 테스트, 커버리지를 실행하기로 한 곳이다. 이 저장소는 공개라 무료다. 이미지에 Java 21과 Android SDK 36이 들어 있다. `ubuntu-latest`는 가리키는 버전이 바뀌므로 버전을 고정한다 | 선택 |
| 실행 위치 | GitHub Actions의 macOS | GitHub 공식 문서는 안드로이드 SDK 도구의 하드웨어 가속을 리눅스 runner에서 지원한다고 적고 있다. 6단계에서 에뮬레이터도 GitHub Actions에서 실행하므로(`project.md` 3절) 같은 환경을 쓰려고 리눅스를 고른다 | 제외 |
| 실행 위치 | 개발자의 노트북 | 배경에 적은 개발자 지시로 실행하지 않는다 | 제외 |
| 실행 위치 | Claude의 클라우드 작업 공간 | Gradle, Google Maven, Maven Central 주소가 차단되어 빌드할 수 없다(2026-12-31 확인) | 제외 |
| 실행 위치 | 2단계에서 CI를 만들 때까지 미룸 | ADR-0001의 구조 변경(1단계 7번 작업)은 테스트가 통과한 뒤에 할 수 있어, 1단계를 끝낼 수 없다 | 제외 |
| 공통 테스트 코드 위치 | `core:testing` 모듈 | `core:domain`, `feature:memory`, `feature:person`이 같은 가짜 Repository를 쓴다. `AndroidFeatureConventionPlugin`에 이 모듈을 추가하는 줄이 주석으로 남아 있다. `assembleDebug`가 이 모듈도 빌드하므로 1단계 8번 작업의 빌드 시간 비교에 영향을 준다 | 선택 |
| 공통 테스트 코드 위치 | AGP의 `testFixtures` | Kotlin 지원을 추가한 AGP 커밋에서는 이름에 `experimental`이 붙은 설정(`android.experimental.enableTestFixturesKotlinSupport`)을 켜야 한다. AGP 8.11.1에서도 같은지는 확인하지 않았다 | 제외 |
| 공통 테스트 코드 위치 | 모듈마다 복사 | 같은 가짜 Repository를 세 모듈에서 따로 고쳐야 한다 | 제외 |

### `testing-setup` skill과 다르게 하는 것

이 작업에 쓰려고 설치한 skill(`skills.md`)의 단계 중 따르지 않는 것이다.

| skill의 단계 | 이 프로젝트 | 이유 |
|---|---|---|
| Hilt 테스트 라이브러리(2단계) | 추가하지 않음 | 이번에 테스트하는 ViewModel은 생성자로, Route는 매개변수로 필요한 것을 직접 넣을 수 있다 |
| JaCoCo(3단계, 14단계) | Kover를 씀 | ADR-0003의 결정. JaCoCo를 제외한 이유는 ADR-0002에 있다 |
| 스크린샷 테스트(3단계, 8단계, 13단계) | 하지 않음 | Compose 스크린샷 도구는 사전 출시 버전(`0.0.1-alpha16` 이상)이 필요하고, Dropshots는 기기가 필요하다. 색, 간격, 글자 모양은 확인하지 않는다(`test-strategy.md` 10절) |
| 모든 ViewModel의 단위 테스트(5단계) | 두 화면이 쓰는 `MemoryMainViewModel`, `PersonDetailViewModel`만 만듦 | `project.md` 7절에서 정한 범위. 나머지는 그 코드를 바꾸는 작업에서 만든다(`01-regression-tests.md` 2절) |
| 기기에서 DB 테스트(7단계) | Robolectric으로 함 | 위 표의 DB 테스트 |
| 항상 상태 복원을 확인(9단계) | `PersonDetailScreen`의 탭만 확인 | 삭제 확인창은 `remember`로 상태를 저장해, 화면이 다시 만들어지면 닫힌다. 유지되는 상태가 아니다 |
| 화면 이동 테스트(10단계) | 이번에 만들지 않음 | 화면 이동은 ADR-0001에서 바꾸는 대상이 아니다. 방법은 아직 정하지 않았다 |
| 여러 화면 크기와 글자 크기(11단계) | 휴대전화 크기 하나로 함 | 이번에 테스트하는 두 화면에는 화면 크기에 따라 달라지는 코드가 없다. `WindowSizeClass`는 `app`에서만 쓴다 |
| 기기 전체 시나리오 테스트(12단계) | 6단계에서 함 | `project.md` 3절 |

## 결정

| 항목 | 결정 |
|---|---|
| 화면과 DB 테스트 | Robolectric 4.18.1, SDK 36 |
| 화면 | Compose UI Test(Compose BOM 2025.04.01에 포함된 버전). `ui-test-manifest`는 공식 문서대로 `debugImplementation`으로 추가하고, 화면 테스트가 있는 모듈(`feature:memory`, `feature:person`)의 release 단위 테스트는 실행하지 않는다. `core:data`와 `core:database`의 release 단위 테스트는 그대로 실행한다 |
| 코루틴 | `kotlinx-coroutines-test` 1.10.1 |
| 의존성 대체 | 가짜 구현. `core:testing` 모듈에 둔다 |
| DB 업데이트 | 스키마 JSON으로 이전 DB 파일을 만들어 `DatabaseModule`로 연다 |
| 실행 위치 | GitHub Actions의 `ubuntu-24.04`. push할 때 실행하고 직접 실행할 수도 있게 한다. `quality-standards.md` 11절에서 통과 조건으로 쓰는 시점이 "지금"인 검사와 커버리지 측정을 실행한다 |
| 워크플로 설정 | 저장소 읽기 권한만 주고 secret은 쓰지 않는다. 로그가 공개되므로 테스트에는 가상 데이터만 쓴다(`AGENTS.md` 3절). 실행 시간 제한(`timeout-minutes`)을 두고(`plan.md` 4.6), 같은 브랜치에 연속으로 push하면 최신 커밋만 실행한다. 한글 테스트 이름 때문에 문자 인코딩을 UTF-8로 지정한다 |
| 노트북에서 실행되는 Hook | 워크플로에서 정적 분석이 실행되면 Hook에서 Detekt를 뺀다(2026-12-31 개발자 결정). Hook의 나머지 검사는 그대로 둔다 |
| 빌드 설정 | Robolectric 공식 문서의 설정(안드로이드 리소스 포함, Java 17 이상에서 필요한 `--add-opens`)을 컨벤션 플러그인 `kguard.android.robolectric`으로 만들어 필요한 모듈에 적용한다. release 단위 테스트를 실행하지 않는 설정도 이 플러그인에 두고, 화면 테스트가 있는 모듈에만 적용한다 |

`plan.md` 1절의 기술 선택 기준으로 판단한 결과는 다음과 같다.

| 질문 | 판단 |
|---|---|
| 개발자가 직접 개입하는 횟수 | push하면 테스트가 실행되므로, 개발자가 기기를 준비하거나 명령을 실행하지 않는다. 대신 push해야 결과를 알 수 있다. push는 사용자가 요청할 때만 한다(`AGENTS.md` 5절) |
| 개발에 걸리는 시간 | 아직 측정하지 않았다. 테스트 실행 시간은 1단계 8번 작업에서 잰다(`01-regression-tests.md` 3절) |
| 코드와 서비스 품질 | 지금은 실질적인 테스트가 0개다. 도입하면 코드를 바꾼 뒤 기존 동작이 유지되는지 확인할 수 있다 |

테스트를 만드는 규칙은 `docs/ai-automation/test-strategy.md`, 이번에 만드는 테스트의 목록은 `docs/ai-automation/01-regression-tests.md`에 있다.

## 확인 결과

2027-01-02에 `17a7fc7`을 GitHub Actions에서 실행했다(https://github.com/kguard/InDiary/actions/runs/53157572832). 모든 검사를 통과했고 6분 58초 걸렸다.

| 확인할 것 | 결과 |
|---|---|
| 저장소를 새로 받은 상태에서 빌드된다 | `assembleDebug` 성공. `local.properties`처럼 커밋하지 않는 파일이 없어도 됨 |
| Kotlin 2.1.20으로 컴파일되고 Java 21, SDK 36에서 실행된다 | Robolectric 4.18.1로 컴파일하고 실행함(Java 21.0.13). 4.16.1로 바꿀 필요가 없음 |
| Compose 화면에서 누르기, 밀기, 확인창이 동작한다 | 두 화면의 테스트 30개 통과 |
| Room DB를 만들고 저장하고 읽는다 | Repository 테스트 9개, DB 업데이트 테스트 2개 통과 |
| 커버리지 명령이 성공하고, Kover가 Robolectric 테스트의 커버리지를 센다 | 줄 커버리지 28.4%. Robolectric으로만 실행하는 `PersonDetailScreen.kt`는 118줄 중 116줄이 실행된 것으로 셈 |
| 정적 분석이 실행된다 | 12개 모듈에서 `detekt` 실행. 규칙을 어긴 import를 넣으면 실패함 |

테스트별 결과와 구현하면서 생긴 문제는 `01-regression-tests.md` 3절에 있다.

## 이 ADR에서 정하지 않은 것

- PR을 열거나 수정할 때의 실행과, 통과하지 못하면 병합을 막는 설정. 2단계에서 정한다(`plan.md` 5절, 6.3).
- 커버리지 하한값. 테스트를 갖춘 뒤 측정해 정한다(`quality-standards.md` 4절).
- 화면 이동 테스트의 방법. 화면 이동 코드가 `hiltViewModel`로 ViewModel을 만들기 때문에 Hilt 테스트 라이브러리가 필요한지 확인해야 한다. 화면 이동을 바꾸는 작업에서 정한다.
- 에뮬레이터에서 실행하는 사용자 시나리오 테스트의 구성. 6단계에서 정한다(`project.md` 3절).

## 승인 후 할 일

- 첫 테스트의 결과를 이 문서에 적은 뒤 상태를 "승인"으로 바꾸고 승인 근거를 적는다(`plan.md` 7.1).
- 이 ADR 경로를 `.claude/settings.json`의 `ask` 규칙에 추가한다(`plan.md` 7.1 적용 방법).
- 새 컨벤션 플러그인은 테스트 실행 여부를 정하는 검사 설정이고, 워크플로 파일(`.github/workflows/`)은 CI 워크플로다. 두 경로를 `project.md`의 기준 문서와 검사 설정 경로 표, `ask` 규칙, `.claude/hooks/project_values.py`에 추가한다(`project.md` 2절).
- `AGENTS.md` 7절과 8절, `project.md` 2절의 도구 상태를 실제에 맞게 고친다.
- 워크플로에서 정적 분석이 실행되는 것을 확인한 뒤 Hook에서 Detekt를 뺀다. `.claude/hooks/`의 두 파일과 `quality-standards.md` 14절을 고친다.

## 출처

- Robolectric 4.18.1: https://github.com/robolectric/robolectric/releases
- Robolectric 사용 기준: https://developer.android.com/training/testing/local-tests/robolectric
- Robolectric 설정: https://robolectric.org/getting-started/
- Robolectric 동작 원리: https://robolectric.org/architecture/
- Compose 테스트 설정: https://developer.android.com/develop/ui/compose/testing
- Compose 테스트의 동기화: https://developer.android.com/develop/ui/compose/testing/synchronization
- `kotlinx-coroutines-test`: https://github.com/Kotlin/kotlinx.coroutines/tree/master/kotlinx-coroutines-test
- TestParameterInjector 1.25: https://github.com/google/TestParameterInjector
- Kotlin 컴파일러: https://github.com/JetBrains/kotlin/releases
- Room 테스트: https://developer.android.com/training/data-storage/room/testing-db
- Room 마이그레이션 테스트: https://developer.android.com/training/data-storage/room/migrating-db-versions#test
- 테스트할 대상: https://developer.android.com/training/testing/fundamentals/what-to-test
- 가짜 구현: https://developer.android.com/training/testing/fundamentals/test-doubles
- GitHub Actions의 구성: https://docs.github.com/en/actions/get-started/understand-github-actions
- GitHub Actions를 시작하는 이벤트: https://docs.github.com/actions/using-workflows/events-that-trigger-workflows
- GitHub이 제공하는 runner: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- 저장소 공개 범위와 로그: https://docs.github.com/articles/setting-repository-visibility
- `ubuntu-24.04` 이미지에 들어 있는 도구: https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md
- Kover의 전체 보고서: https://kotlin.github.io/kotlinx-kover/gradle-plugin/
- AGP `testFixtures`의 Kotlin 지원: https://android.googlesource.com/platform/tools/base.git/+/d59e14a47b09934c8c510174fceab9a290fe072d
