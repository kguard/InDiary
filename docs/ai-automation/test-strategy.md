# 테스트 전략

무엇을 어떤 방법으로 테스트할지 정한 문서다. 개발자와 모든 AI Agent에 적용한다.

| 구분 | 적용 대상 | 다른 프로젝트에서 |
|---|---|---|
| 1부 공통 | 모든 프로젝트 | 그대로 쓴다 |
| 2부 안드로이드 | Kotlin과 Compose를 쓰는 안드로이드 프로젝트 | 해당하면 그대로 쓴다 |
| 3부 이 프로젝트의 테스트 | 이 저장소 | 새로 작성한다 |

- 1부와 2부에는 특정 프로젝트의 이름, 모듈, 클래스를 적지 않는다.
- 기준 문서이므로 사용자의 명시적 승인 후 변경한다(`plan.md` 7.1).
- 테스트의 통과 조건과 커버리지 하한값은 `quality-standards.md`를 따른다.

---

## 1부. 공통

### 1. 테스트를 만드는 때

| 작업 | 테스트 |
|---|---|
| 새 기능 | 추가한 동작을 확인하는 테스트를 같은 변경에 넣는다 |
| 기존 동작 변경 | 바뀐 동작에 맞게 테스트를 고친다. 바꾸지 않은 동작의 테스트는 고치지 않고 통과해야 한다 |
| 버그 수정 | 버그를 재현하는 테스트를 먼저 만들어 실패하는 것을 확인한 뒤 고친다 |
| 동작을 바꾸지 않는 구조 변경 | 바꾸기 전에 지금 동작을 확인하는 테스트를 통과시키고, 바꾼 뒤 같은 테스트를 통과시킨다 |
| 저장된 데이터의 형식 변경 | 이전 형식으로 저장된 데이터가 유지되는지 확인하는 테스트를 같은 변경에 넣는다 |

테스트가 없는 기존 코드는 그 코드를 바꾸는 작업에서 먼저 테스트를 만든다.

### 2. 확인할 내용

- 사용자가 보는 결과, 저장된 데이터, 다른 코드에 전달한 값을 확인한다. 내부에서 어떤 함수를 어떤 순서로 불렀는지는 확인하지 않는다.
- 정상인 경우와 함께 빈 값, null, 빈 목록, 허용 범위의 양쪽 끝, 실패하는 경우 중 해당하는 것을 확인한다.
- 다음은 테스트를 만들지 않는다.
  - 프레임워크와 라이브러리 자체의 동작
  - 도구가 생성한 코드
  - 의존성 주입 설정

### 3. 방법을 고르는 순서

1. 프레임워크 없이 확인할 수 있으면 단위 테스트로 한다.
2. 프레임워크가 필요하면 기기나 에뮬레이터 없이 실행할 수 있는 방법으로 한다.
3. 기기나 에뮬레이터에서만 확인할 수 있는 것만 기기 테스트로 한다.

### 4. 작성 규칙

- 테스트 하나는 한 가지 동작을 확인한다. 이름에 조건과 결과를 적는다.
- 어떤 순서로 실행해도, 하나만 실행해도 결과가 같게 한다. 테스트마다 데이터를 새로 만든다.
- 네트워크, 실행한 날짜와 시각, 컴퓨터 설정에 따라 결과가 달라지지 않게 한다. 오늘 날짜로 계산하는 코드는 날짜를 밖에서 받게 만들어 고정된 날짜로 확인한다. 기존 코드가 안에서 오늘 날짜를 읽으면 입력값을 오늘 날짜에서 만들어 넣는다.
- 정해진 시간을 기다리는 방법(`sleep` 등)을 쓰지 않는다.
- 기대값은 직접 적는다. 확인하려는 코드의 계산을 테스트에 그대로 옮기지 않는다.
- 한 데이터의 항목에는 서로 다른 값을 넣는다. 값이 같으면 항목이 서로 뒤바뀌어 저장돼도 찾지 못한다.
- 가상 데이터만 쓴다(`plan.md` 6.5).

### 5. 의존성 대체

- DB, 네트워크처럼 프레임워크나 외부 연결이 필요한 의존성만 대체한다. 나머지는 실제 구현을 쓴다.
- 저장과 조회 자체를 확인하는 테스트에서는 DB를 대체하지 않는다.
- 대체할 때는 메모리에 데이터를 저장하면서 실제 구현과 같은 규칙으로 동작하는 가짜 구현을 만들어 쓴다.
- mock 라이브러리는 가짜 구현을 만들 수 없을 때만 승인을 받아 추가한다.
- 같은 가짜 구현을 여러 곳에 따로 만들지 않는다.

### 6. 테스트가 잘못을 찾는지 확인

- 새 테스트는 확인하려는 코드를 일부러 틀리게 바꿔 실패하는 것을 한 번 확인하고 되돌린다. 실패하지 않으면 테스트를 고친다.
- 어떤 코드를 바꿔 실패를 확인했는지 작업 결과에 적는다.

### 7. 테스트가 실패할 때

- 원인을 먼저 찾는다. 코드가 틀렸으면 코드를 고친다. 요구사항이 바뀌었으면 테스트를 고치고 이유를 적는다.
- 통과시키려고 기대값을 지금 나온 결과로 바꾸지 않는다. 실패하는 테스트를 지우거나 끄지 않는다(`quality-standards.md` 5절).
- 같은 코드에서 결과가 바뀌는 테스트는 통과로 보지 않는다. 다시 실행해 통과해도 원인을 찾아 고친다.

### 8. 기존 코드의 결함

- 지금 코드에 결함이 있으면 잘못된 결과를 기대값으로 넣지 않는다. 그 동작은 테스트에서 빼고 3부에 적는다.
- 결함은 별도 작업에서 재현 테스트와 함께 고친다(1절).

### 9. 확인하지 못한 것

테스트로 확인하지 못한 동작은 작업 결과에 이유와 함께 적는다(`plan.md` 4.3 검토 자료).

---

## 2부. 안드로이드

### 10. 대상별 방법

| 대상 | 방법 | 실행 환경 |
|---|---|---|
| UseCase, 계산, 변환 | JUnit4. 코루틴을 쓰면 `kotlinx-coroutines-test`. Repository는 가짜 구현 | JVM |
| ViewModel | JUnit4와 `kotlinx-coroutines-test`. UseCase는 실제 코드, Repository는 가짜 구현 | JVM |
| Repository, DAO, Room 타입 변환 | 메모리 DB에 저장하고 다시 읽음 | Robolectric |
| DB 업데이트 | 이전 버전의 DB 파일을 만들어 앱의 DB 생성 코드로 엶(14절) | Robolectric |
| 화면 | Compose UI Test | Robolectric |
| 시스템 화면, 권한 창, 사진 선택 화면 | 기기나 에뮬레이터 | 기기, 에뮬레이터 |

- JVM과 Robolectric 테스트는 `src/test`에, 기기나 에뮬레이터가 필요한 테스트는 `src/androidTest`에 둔다.
- `Activity`와 Hilt 모듈의 테스트는 따로 만들지 않는다. Compose 화면은 동작만 확인하고 색, 간격, 글자 모양은 확인하지 않는다.

### 11. Robolectric

- 안드로이드 클래스가 필요한 테스트에만 쓴다.
- 대상 SDK를 지원하는 안정 버전을 쓴다. 프로젝트의 Kotlin 버전으로 컴파일되는지 실제로 실행해 확인한다.
- 앱의 대상 SDK로 실행한다.
- 기본 화면 크기는 320×470dp다. 화면 테스트는 화면 크기를 `src/test/resources/robolectric.properties`에 정한다.
- 처음 실행할 때 그 SDK의 안드로이드 파일을 내려받으므로 인터넷 연결이 필요하다.

### 12. ViewModel 테스트

- ViewModel은 생성자로 직접 만든다. Hilt 테스트 라이브러리를 쓰지 않는다.
- `Dispatchers.Main`을 테스트용으로 바꾸는 JUnit 규칙을 쓰고 `runTest`로 실행한다.
- 공개된 `StateFlow`의 값과 가짜 구현에 저장된 데이터를 확인한다.

### 13. 화면 테스트

- 화면 테스트용 액티비티(`ui-test-manifest`)는 debug에만 추가하고, 화면 테스트가 있는 모듈의 release 단위 테스트는 실행하지 않는다. 같은 테스트를 debug에서 실행한다.
- 앱 테마를 적용하고 Screen에 값과 콜백을 넣어 실행한다. 화면에 보이는 내용과 콜백으로 전달된 값을 확인한다.
- Route 테스트는 ViewModel과 화면의 연결만 확인한다. 불러온 값이 화면에 나오는지, 화면의 동작이 ViewModel과 화면 이동 콜백으로 이어지는지 본다.
- 화면 요소는 보이는 문자열, 설명(`contentDescription`), 역할로 찾는다. 조건을 세 개 넘게 합쳐야 찾을 수 있으면 `testTag`를 추가한다. 앱 코드를 바꾸지 않는 작업에서 구분할 방법이 없으면 화면에 놓인 순서로 찾고 작업 결과에 적는다.
- 문자열 리소스를 쓰는 문구는 리소스로 읽어 찾는다.
- 누르기와 밀기는 실제 입력으로 실행한다. 화면의 상태를 테스트에서 직접 바꾸지 않는다.
- 항목을 지우거나 순서가 바뀌는 목록은 바뀐 뒤에 다른 항목을 조작했을 때 그 항목이 전달되는지도 확인한다.
- 화면이 다시 만들어져도 유지돼야 하는 상태는 `StateRestorationTester`로 확인한다.

### 14. DB 테스트

저장과 조회:

- 모든 항목에 값을 넣어 저장하고 다시 읽어 전체를 비교한다. null을 허용하는 항목은 null도 확인한다.
- 수정과 삭제는 다른 행이 그대로인지도 확인한다.

DB 업데이트:

- 저장소에 있는 스키마 JSON의 버전마다 그 버전의 DB 파일을 만들고 가상 데이터를 넣는다. 그 파일을 앱이 실제로 쓰는 DB 생성 코드로 열어 넣은 값이 모두 남아 있는지 확인한다. 마이그레이션에서 값을 바꾸는 항목은 바뀐 값을 확인한다.
- 마이그레이션을 테스트에서 따로 넣지 않는다. 따로 넣으면 앱에 등록하지 않은 마이그레이션을 찾지 못한다.
- 스키마 버전을 추가하면 그 버전의 가상 데이터를 테스트에 추가한다. 추가하지 않으면 테스트가 실패하게 만든다.

이 방법으로 확인하지 못하는 것:

- Android 공식 문서는 Room 테스트를 기기에서 하도록 권하고 Robolectric은 권하지 않는다. 기기의 SQLite 버전은 OS 버전마다 다르며, 테스트에 쓰인 버전과 다를 수 있다.
- 그래서 마이그레이션에 SQL을 직접 쓰면, 그 문법이 최소 지원 OS의 SQLite 버전에서 지원되는지 Android의 SQLite 버전 표와 SQLite 공식 문서로 확인하고 결과를 적는다.

---

## 3부. 이 프로젝트의 테스트

### 15. 도구

버전은 `gradle/libs.versions.toml`에서 관리하고(kotlin-test는 Kotlin 버전을 따른다), 선택 이유는 ADR-0005에 적는다.

| 도구 | 쓰는 곳 |
|---|---|
| JUnit4, kotlin-test | 모든 테스트 |
| `kotlinx-coroutines-test` | 코루틴을 쓰는 테스트. `kotlinx-coroutines-android`와 같은 버전을 쓴다 |
| Robolectric | 화면, DB |
| Compose UI Test(`ui-test-junit4`, `ui-test-manifest`) | 화면. Compose BOM에 포함된 버전을 쓴다 |

스크린샷 테스트는 하지 않는다. 화면 이동 테스트의 방법은 아직 정하지 않았다(ADR-0005).

### 16. 위치와 이름

| 위치 | 내용 |
|---|---|
| `core:testing` | 여러 모듈이 함께 쓰는 가짜 Repository, 예시 데이터, `Dispatchers.Main`을 바꾸는 규칙. `testImplementation`으로만 추가하고 앱에는 넣지 않는다 |
| 각 모듈의 `src/test` | 그 모듈의 테스트. 대상 클래스와 같은 패키지에 둔다 |
| `app`의 `src/test` | 모든 모듈을 검사하는 아키텍처 규칙 테스트(Konsist, ADR-0003). 1단계 7번 작업에서 만든다 |

- 테스트 클래스는 `<대상>Test`로 짓는다. 예: `PersonUseCaseTest`, `PersonDetailScreenTest`
- 가짜 구현은 `Fake<인터페이스 이름>`으로 짓는다. 예: `FakePersonRepository`. `Impl`은 앱의 실제 구현에만 쓴다(`development-rules.md` 12절).
- 테스트 함수는 백틱 안에 조건과 결과를 한국어로 적는다. 예: `` `이름이 비어 있으면 추가하지 않는다` ``
- 테스트는 GitHub Actions에서 실행한다(ADR-0005). 개발자의 노트북에서는 테스트, 빌드, 앱을 실행하지 않는다.
- 코드나 테스트를 바꾸면 main이 아닌 브랜치에 push해 GitHub Actions에서 통과하는 것을 확인한 뒤 main에 넣는다.
- 실패하는 것을 확인할 때도(1절 버그 수정, 6절) 브랜치에 push해 실행한다. 6절에서 일부러 틀리게 바꾼 커밋은 main에 넣지 않는다. 서로 영향을 주지 않는 곳은 한 번에 여러 곳을 바꿔 실행 횟수를 줄인다.
- 테스트는 문자 인코딩이 UTF-8인 환경에서 실행한다. 한글 이름이 클래스 파일 이름에 들어가므로, 다른 환경에서는 클래스를 찾지 못해 실패할 수 있다.
- 화면 테스트의 크기는 Compose 미리보기의 휴대전화 크기(`Devices.PHONE`)와 같은 411×891dp로 한다.
- 실행 명령은 `AGENTS.md` 7절에 있다.
- 계측 테스트(`src/androidTest`)는 만들지 않는다. 개인 기기에서 실행하지 않으며(`AGENTS.md` 10절), 에뮬레이터에서 자동으로 실행하는 사용자 시나리오 테스트는 6단계에서 추가한다(`project.md` 3절).

### 17. 테스트에서 뺀 결함

2026-12-31 `3037454` 기준이다. `development-rules.md` 16절에 이미 적힌 것은 다시 적지 않는다. 결함을 고치면 재현 테스트를 추가하고 승인을 받아 행을 지운다.

| 결함 | 내용 |
|---|---|
| 추억을 지운 뒤 이어서 다른 추억을 밀어 삭제 | `MemoryMainScreen`의 목록에 `key`가 없어 밀기 상태가 목록의 위치에 묶이고, 상태를 처음 만들 때의 추억을 계속 가리킨다. 추억 A, B, C 중 A를 지운 뒤 화면을 벗어나지 않고 C를 밀면 확인창에 B가 나오고, 삭제를 누르면 B가 지워진다. B를 밀면 이미 지운 A가 나오고 B는 지워지지 않는다. 사람 상세의 추억 탭도 같은 화면을 쓴다. 추억 상세에서 삭제하고 추억 목록으로 돌아왔을 때도, 이전 목록을 먼저 그린 뒤 새 목록으로 바꾸면 같은 일이 생긴다 |
| 제목이나 이름을 수정하고 목록으로 돌아와 밀어 삭제 | 위와 같은 이유로 확인창에 수정 전 제목이 나올 수 있다. `PersonMainScreen`에는 `key`가 있지만 상태가 처음 받은 사람을 계속 가리키므로 수정 전 이름이 나올 수 있다. 삭제되는 대상은 맞다 |
| 확인창이 뜨자마자 버튼을 누름 | 밀기 콜백은 손을 뗄 때와 카드가 끝까지 밀린 뒤에 한 번씩 불리고, 부를 때마다 확인창을 연다. 그 사이에 취소나 삭제를 누르면 닫힌 확인창이 다시 뜰 수 있다. `PersonMainScreen`도 같다 |
| 추억 상세에서 삭제하고 사람 상세로 돌아와 그 추억을 다시 누름 | 추억 탭의 목록을 다시 불러오지 않아(`development-rules.md` 16절) 지운 추억이 남아 있다. 누르면 `MemoryDetailViewModel`이 없는 번호를 조회해 `IllegalStateException`이 나고 처리하는 코드가 없다. 추억을 모두 지웠어도 그 사람을 삭제할 수 없다는 안내가 나온다 |
| 월이 `00`인 생년월일 | `PersonAddScreen`과 `PersonUpdateScreen`의 검사를 통과해 저장된다. 그 사람의 상세 화면을 열면 `PersonDetailViewModel.getAge`에서 `DateTimeParseException`이 나고 처리하는 코드가 없다. 수정 화면은 상세 화면을 거쳐야 열린다 |
| 없는 날짜의 생년월일 | `20000230`처럼 없는 날짜가 저장되고, 나이는 그 달의 마지막 날로 계산된다 |
| 미래의 생년월일 | 저장되고 나이가 음수로 나온다 |
| 생년월일이 null | `PersonDetailScreen`에 `null`이라는 글자가 보인다. 사람 정보를 불러오기 전의 초기값도 null이다 |

---

## 참고한 문서

- Robolectric 사용 기준: https://developer.android.com/training/testing/local-tests/robolectric
- 테스트할 대상: https://developer.android.com/training/testing/fundamentals/what-to-test
- 가짜 구현: https://developer.android.com/training/testing/fundamentals/test-doubles
- 코루틴 테스트: https://developer.android.com/kotlin/coroutines/test
- 테스트의 안정성: https://developer.android.com/training/testing/instrumented-tests/stability
- Compose 테스트: https://developer.android.com/develop/ui/compose/testing
- Compose 목록의 `key`: https://developer.android.com/develop/ui/compose/lists
- Room 테스트: https://developer.android.com/training/data-storage/room/testing-db
- Room 마이그레이션 테스트: https://developer.android.com/training/data-storage/room/migrating-db-versions#test
- Android의 SQLite 버전 표: https://developer.android.com/reference/android/database/sqlite/package-summary
- SQLite 3.35.0 변경 내용: https://sqlite.org/releaselog/3_35_0.html
- Robolectric 설정: https://robolectric.org/getting-started/
- `testing-setup` skill: `.claude/skills/testing-setup/`
