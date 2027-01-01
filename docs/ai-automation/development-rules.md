# 개발 규칙

코드를 작성하고 리뷰할 때 따르는 규칙이다. 개발자와 모든 AI Agent에 적용한다.

| 구분 | 적용 대상 | 다른 프로젝트에서 |
|---|---|---|
| 1부 공통 | 모든 프로젝트 | 그대로 쓴다 |
| 2부 안드로이드 | Kotlin과 Compose를 쓰는 안드로이드 프로젝트 | 해당하면 그대로 쓴다 |
| 3부 이 프로젝트의 규칙 | 이 저장소 | 새로 작성한다 |

- 1부와 2부에는 특정 프로젝트의 이름, 모듈, 클래스를 적지 않는다.
- 기준 문서이므로 사용자의 명시적 승인 후 변경한다(`plan.md` 7.1).
- 인증 정보, 의존성 버전, 커밋, 빌드 명령, 기기 데이터는 `AGENTS.md`를 따른다.
- 테스트 작성 방법은 `test-strategy.md`, 검사 기준값은 `quality-standards.md`를 따른다.

---

## 1부. 공통

### 1. 작업 범위

- 요청받은 작업에 필요한 코드만 바꾼다. 관련 없는 정리나 리팩터링을 함께 하지 않는다.
- 새로 쓰는 코드와 이번에 바꾸는 부분은 이 규칙을 따른다. 주변의 기존 코드가 규칙과 달라도 따라 쓰지 않는다.
- 작업과 관련 없는 기존 코드가 규칙과 다르면 고치지 않고 알린다. 이미 문서에 기록된 것은 다시 알리지 않는다.
- 같은 역할의 함수나 컴포넌트가 이미 있으면 새로 만들지 않고 그것을 쓴다.
- 지금 쓰지 않는 기능, 매개변수, 추상화를 미리 만들지 않는다.

### 2. 코드 작성

- 사용하지 않는 코드와 주석 처리한 코드를 남기지 않는다.
- 주석에는 코드만 보고 알 수 없는 이유를 적는다.
- 예외를 잡고 아무 처리 없이 넘어가지 않는다.

### 3. 작업을 마칠 때

- 변경한 내용에 맞는 빌드, 테스트, 검사를 실행하고 실제 결과를 적는다.
- 실행하지 않은 검사는 실행하지 않았다고 적고 이유를 적는다.
- 원래 실패하던 검사와 이번 변경으로 새로 실패한 검사를 구분해서 적는다.

### 4. 코드 리뷰

변경된 코드와 그 영향을 받는 코드를 리뷰한다. AI 리뷰는 보조 판정이며 단독으로 병합 조건이 되지 않는다(`plan.md` 4.2).

| 항목 | 확인할 내용 |
|---|---|
| 요구사항 | 요청한 내용을 모두 구현했는가. 요청하지 않은 동작이 바뀌지 않았는가 |
| 변경 범위 | 관련 없는 코드를 바꾸지 않았는가 |
| 구조와 의존 | 코드가 맞는 모듈과 계층에 있는가. 허용하지 않는 의존이 생기지 않았는가 |
| 이름 | 이름 규칙을 따르는가. 이름과 실제 동작이 일치하는가 |
| 로직 | 빈 값, null, 빈 목록, 경곗값에서 맞게 동작하는가 |
| 오류 처리 | 실패할 수 있는 작업을 처리하는가. 사용자가 실패를 알 수 있는가 |
| 비동기 | 취소, 중복 실행, 실행 순서 때문에 잘못되는 경우가 없는가 |
| 사용자 데이터 | 저장된 데이터가 사라지거나 잘못 바뀌지 않는가. 로그나 저장소에 개인 정보가 남지 않는가 |
| 테스트 | 바뀐 동작을 확인하는 테스트가 있는가. 빠진 예외 상황이 없는가 |

리뷰 의견은 다음과 같이 적는다.

- 실제 코드를 열어 확인한 문제만 적는다. 확인하지 못한 것은 확인하지 못했다고 적는다.
- 파일과 위치, 문제가 생기는 상황, 근거, 고치는 방법을 함께 적는다.
- "반드시 수정"과 "제안"으로 구분한다. 잘못된 동작, 데이터 손실, 보안 문제, 요구사항 불일치, 규칙 위반은 "반드시 수정"이고 나머지는 "제안"이다.
- 자동 검사가 이미 찾은 문제는 다시 적지 않는다.
- 문제가 없으면 없다고 적는다.

---

## 2부. 안드로이드

### 5. 계층과 상태

- 화면은 ViewModel에, ViewModel은 데이터 계층에 데이터를 요청한다. 화면과 ViewModel은 DAO 같은 데이터 소스를 직접 쓰지 않고 Repository를 거친다.
- ViewModel은 `Activity`, `Context`, `Resources`를 갖지 않는다.
- ViewModel은 화면 단위 Composable에서만 받는다. 그 아래 Composable에는 필요한 값과 콜백만 전달한다.
- 상태는 ViewModel 안에 `private val _name = MutableStateFlow(...)`로 두고, 밖에는 `StateFlow`로 공개한다.
- ViewModel의 코루틴은 `viewModelScope`에서 실행한다. 앱 코드에서 `GlobalScope`와 `runBlocking`을 쓰지 않는다.
- 예상되는 예외는 `viewModelScope`에서 실행하는 코루틴 안에서 잡는다. `CancellationException`은 잡아서 없애지 않는다.
- 의존성은 생성자로 주입받는다.

### 6. Compose

- 화면에서 Flow는 `collectAsStateWithLifecycle()`로 수집한다.
- Composable 본문에서 데이터 조회, 저장, 화면 이동을 직접 호출하지 않는다. 본문은 재구성될 때마다 다시 실행될 수 있다.
  - 한 번만 불러오면 되는 데이터는 ViewModel의 `init`에서 불러온다.
  - 다른 화면에서 바뀔 수 있는 데이터는 화면에 돌아왔을 때도 다시 불러온다. ViewModel은 뒤로 가기 목록에 남아 있는 동안 유지되므로 `init`만으로는 갱신되지 않는다. 화면 단위 Composable의 `LaunchedEffect`에서 불러오거나 데이터 변경을 `Flow`로 받는다.
  - 사용자 동작은 클릭 같은 이벤트 콜백에서 처리한다.
  - 같은 데이터를 `init`과 `LaunchedEffect`에서 함께 불러오지 않는다.
- 저장과 삭제는 다음을 지킨다.
  - 끝나기 전에 다시 눌러도 한 번만 실행한다.
  - 성공한 것을 확인하고 화면을 닫는다. 먼저 닫으면 실패를 알릴 수 없고, ViewModel이 사라지면서 작업이 취소될 수 있다.
  - 저장 완료처럼 한 번만 처리할 상태는 처리한 직후 되돌린다. 남아 있으면 화면을 다시 열었을 때 또 처리된다.
  - 여러 화면이 ViewModel을 함께 쓰면 입력 오류 같은 화면 상태를 화면을 열 때 초기화한다.
- 화면에 보이는 문자열은 문자열 리소스를 쓴다. 미리보기의 예시 값은 제외한다.
- 색과 글자 모양은 `MaterialTheme`에서 가져온다. 새 색이 필요하면 테마에 추가한다. `Color.Transparent`는 직접 써도 된다.

### 7. Kotlin

- 다른 모듈에서 쓰지 않는 선언은 `private` 또는 `internal`로 둔다. ViewModel, Hilt 모듈처럼 라이브러리의 생성 코드가 참조하는 클래스는 제외한다.
- `!!`를 쓰지 않는다. null인 경우를 처리하고, null이면 안 되는 값은 메시지를 넣은 `requireNotNull`로 확인한다.
- 와일드카드 import(`import a.b.*`)를 쓰지 않는다.

### 8. 이름

| 대상 | 규칙 | 예 |
|---|---|---|
| 패키지 | 소문자, 밑줄 없음 | `com.example.orders` |
| 클래스, 인터페이스, object | 대문자로 시작하는 카멜 표기 | `OrderRepository` |
| 함수, 변수 | 소문자로 시작하는 카멜 표기. 동작을 하는 함수는 동사로 시작 | `deleteOrder` |
| UI를 그리는 Composable | 대문자로 시작하는 카멜 표기, 명사 | `OrderCard` |
| `const val` | 대문자와 밑줄 | `ORDER_ID` |
| 공개 상태의 내부 변수 | 공개 이름 앞에 밑줄 | `_orders` |
| Kotlin 파일 | 클래스가 하나면 클래스 이름, 최상위 함수만 있으면 내용을 나타내는 이름 | `OrderNavigation.kt` |

---

## 3부. 이 프로젝트의 규칙

### 9. 모듈 의존 관계

모듈의 역할은 `AGENTS.md` 8절에 있다. 앱 코드(`src/main`)에서 import할 수 있는 모듈은 다음과 같다.

| 모듈 | import할 수 있는 모듈 |
|---|---|
| `app` | 모든 `feature`, `core:ui`, `core:designsystem` |
| `feature:*` | `core:domain`, `core:model`, `core:ui`, `core:designsystem`, `core:common` |
| `core:ui` | `core:designsystem`, `core:model` |
| `core:domain` | `core:data`, `core:model` |
| `core:data` | `core:database`, `core:model` |
| `core:database` | `core:model` |
| `core:testing` | `core:data`, `core:model` |
| `core:designsystem`, `core:model`, `core:common` | 없음 |

- `core:testing`은 테스트에서만 쓰는 모듈이다(1단계 5번 작업에서 만듦). 다른 모듈은 `testImplementation`으로만 추가하고 앱 코드에서 import하지 않는다. 넣는 것은 `test-strategy.md` 16절에 있다.
- `feature`끼리 의존하지 않는다(ADR-0001, `AGENTS.md` 9절).
- 표에 없는 모듈이 필요하면 이유를 제시하고 승인을 받아 표를 먼저 고친다. 모듈을 새로 만들거나 없앨 때도 승인을 받는다.
- 빌드 파일의 모듈 의존은 표에 있는 것만 `implementation`으로 추가한다.
- 지금 빌드 파일에는 표보다 많은 의존이 선언되어 있다. 선언되어 있어도 코드에서는 표를 따른다.
  - `app`: `core:model`, `core:data`, `core:domain`, `core:database`, `core:common`
  - 모든 `feature`: `core:data`(`kguard.android.feature` 플러그인이 추가)
  - `core:ui`: `core:domain`
- 이미 선언된 의존을 지우는 일은 빌드로 확인하는 별도 작업으로 한다.
- `core:network`는 비어 있어 표에 없다. 네트워크 기능을 추가할 때 정한다.

### 10. 데이터 흐름

```text
Route → ViewModel → UseCase → Repository → DAO
```

- ViewModel은 Repository를 직접 쓰지 않고 `core:domain`의 UseCase를 쓴다.
- Room Entity는 `core:database`와 `core:data`에서만 쓴다. 나머지 모듈은 `core:model`의 도메인 모델을 쓴다.
- Entity와 도메인 모델의 변환은 방향마다 함수 하나로 `entity` 패키지에 두고, 이름을 붙인 인자로 쓴다. Repository에서 Entity를 직접 만들지 않는다.
- 입력값 검증과 업무 규칙은 `core:domain`에 한 번만 두고, 추가와 수정에 똑같이 적용한다.
  - 사용자가 고칠 수 있는 입력 오류는 예외가 아니라 UseCase의 검사 결과로 돌려준다. 여러 입력의 오류를 한 번에 표시할 수 있어야 한다. 화면은 이 결과를 ViewModel에서 받아 표시한다.
  - 즐겨찾기처럼 입력 화면을 거치지 않는 변경은 입력값 검증이 없는 별도 함수로 한다. 이미 저장된 데이터는 새 검증을 통과하지 못할 수 있다.
- UseCase가 던지는 예외가 있으면 ViewModel에서 처리하고, 화면이 알 수 있는 상태로 바꾼다.

### 11. 패키지 구조

| 위치 | 넣는 것 |
|---|---|
| `app`의 `compose` | 진입 Activity |
| `app`의 `compose/navigation` | 전체 화면 이동 연결, 하단 탭 목적지 |
| `app`의 `compose/ui` | 앱 화면 틀, 앱 상태, 시작 화면 |
| `feature`의 `screen` | Route, Screen, 화면 전용 다이얼로그 |
| `feature`의 `component` | 그 기능에서만 쓰는 UI |
| `feature`의 `viewmodel` | ViewModel |
| `feature`의 `navigation` | 경로 상수, 이동 함수, 화면 등록 함수 |
| `core:ui` | 여러 기능이 함께 쓰는 UI. 도메인 모델을 쓸 수 있다 |
| `core:designsystem`의 `component`, `theme`, `util` | 공통 디자인 컴포넌트, 테마, UI 보조 함수. 도메인 모델을 쓰지 않는다 |
| `core:domain` | UseCase |
| `core:data`의 `repository`, `repositoryimpl` | Repository 인터페이스, 구현 |
| `core:database`의 `dao`, `entity`, `database` | DAO, Entity와 변환 함수, DB 클래스와 타입 변환 |
| `core:model` | 도메인 모델, 도메인 예외 |
| `core:common` | 여러 모듈이 쓰고 UI나 도메인에 속하지 않는 보조 코드 |
| 각 모듈의 `di` | Hilt 모듈 |

- 문자열과 이미지 리소스는 한 기능에서만 쓰면 그 `feature`에, 여러 모듈이나 `core:ui`에서 쓰면 `core:designsystem`에 둔다.
- 같은 이름의 리소스를 여러 모듈에 두지 않는다. 이름이 같으면 하나만 앱에 쓰이고 나머지는 무시된다. `app`에 있으면 `app`의 것이 쓰인다.
- 리소스를 추가하거나 고치기 전에 모든 모듈에서 같은 이름이 있는지 확인한다. 쓰이지 않는 쪽만 고치면 화면에 반영되지 않는다.
- 겹친 리소스를 하나로 합칠 때는 지금 화면에 보이는 값을 남긴다.

### 12. 이름

8절에 더해 아래 표를 따른다.

Detekt는 Composable 함수의 이름을 검사하지 않게 설정되어 있다(`quality-standards.md` 8절). Composable 이름은 리뷰에서 8절 규칙으로 확인한다.

| 대상 | 규칙 | 예 |
|---|---|---|
| 화면 | `<대상><동작>Route`, `<대상><동작>Screen` | `PersonAddRoute`, `PersonAddScreen` |
| ViewModel | `<대상><동작>ViewModel` | `PersonAddViewModel` |
| UseCase | `<대상>UseCase` | `MemoryUseCase` |
| Repository | `<대상>Repository`, 구현은 뒤에 `Impl` | `PersonRepositoryImpl` |
| DAO | `<대상>DAO` | `MemoryDAO` |
| Entity | `<대상>` | `Memory` |
| 도메인 모델 | `Domain<대상>` | `DomainMemory` |
| Entity 변환 함수 | 도메인 모델로 `toDomain<대상>`, Entity로 `to<대상>` | `toDomainPerson`, `toPerson` |
| 경로 상수 | `<대상>_<동작>_ROUTE` | `PERSON_MAIN_ROUTE` |
| 이동 함수 | `navigateTo<대상><동작>` | `navigateToMemoryDetail` |
| 화면 등록 함수 | `<대상><동작>Screen`(소문자로 시작) | `memoryDetailScreen` |
| 공통 디자인 컴포넌트 | `Indiary<이름>` | `IndiaryTextField` |
| 이벤트 매개변수 | `on`으로 시작 | `onCardClick` |
| 미리보기 | `<대상>Prev` | `MemoryCardPrev` |
| 문자열 리소스 | 대문자로 시작하는 카멜 표기(`app_name` 제외) | `NameEmptyError` |
| 이미지 리소스 | 아이콘은 `ic_`, 배경은 `bg_`로 시작. 소문자와 밑줄 | `ic_star_fill` |

### 13. 화면 작성

- ViewModel을 쓰는 화면은 Route와 Screen으로 나눈다.
  - Route: ViewModel을 받아 상태를 수집하고 콜백을 연결한다.
  - Screen: 값과 콜백만 매개변수로 받는다.
- 버튼, 입력창, 상단 바, 탭은 `core:designsystem`의 `Indiary…` 컴포넌트를 먼저 쓴다.
- ViewModel의 상태는 지금처럼 값마다 `StateFlow`로 공개한다. 하나의 상태 클래스로 합치려면 별도 작업으로 승인을 받는다.

### 14. DB 변경

- 스키마를 바꾸면 버전 올리기, 기존 데이터를 유지하는 마이그레이션, 새 스키마 JSON을 같은 변경에 넣는다.
- Entity에 항목을 추가할 때 Kotlin 생성자에는 기본값을 넣지 않는다. 기본값이 있으면 저장 코드에서 빠뜨려도 컴파일되고 값이 저장되지 않는다.
- null을 허용하지 않는 항목은 기존 행에 넣을 DB 기본값을 `@ColumnInfo(defaultValue = ...)`나 마이그레이션에 지정한다.
- 마이그레이션 없이 버전을 올리지 않는다. `DatabaseModule`에 `fallbackToDestructiveMigration`이 설정되어 있어, 마이그레이션이 없으면 오류가 나는 대신 사용자의 기록이 삭제된다.
- DB 마이그레이션은 개발자 승인을 받는다(`plan.md` 4.3).

### 15. 리뷰 추가 항목

4절에 더해 다음을 확인한다.

| 항목 | 확인할 내용 |
|---|---|
| 의존 관계 | 9절 표에 없는 import나 모듈 의존이 추가되지 않았는가 |
| 화면 | Screen이 ViewModel을 받지 않는가. Composable 본문에서 ViewModel의 조회·저장 함수를 호출하지 않는가. 다른 화면에서 데이터를 바꾸고 돌아왔을 때 갱신되는가 |
| 저장·삭제 | 연속으로 눌러도 한 번만 실행되는가. 저장한 뒤 같은 화면을 다시 열어도 정상인가. 저장 함수를 바꿨으면 그 함수를 쓰는 다른 화면도 확인했는가 |
| DB | 스키마가 바뀌었으면 버전, 마이그레이션, 스키마 JSON이 모두 있는가. 추가한 항목이 저장과 조회 양쪽에 반영되었는가 |
| 리소스 | 다른 모듈에 같은 이름이 있는가. 겹친 것을 정리하면서 화면 문구가 바뀌지 않았는가 |
| 사람 삭제 | 추억이 남아 있는 사람을 삭제하는 경우를 처리하는가. `Memory`가 `Person`을 외래 키로 참조한다 |
| 공통 모듈 | 공통 모듈(`project.md` 4절)을 바꿨으면 모든 `feature`에 미치는 영향을 확인했는가 |

### 16. 지금 코드에서 규칙과 다른 곳

2026-12-28 `c834bd5` 기준이다. 관련 없는 작업에서 함께 고치지 않는다. 고친 뒤에는 승인을 받아 해당 행을 지운다. 목록에 있는데 코드에서 이미 고쳐져 있으면 목록이 오래된 것이다.

| 절 | 규칙 | 다른 곳 |
|---|---|---|
| 2 | 사용하지 않는 코드 | `ListLiveData`, `Utils`, `InvalidMemoryException`, `PersonRepository`의 `getPersonsName`과 `getPersonId`를 쓰는 곳이 없음. `IndiaryButton`은 미리보기에서만 씀 |
| 2 | 주석 처리한 코드 | `IndiaryNavHost`, `IndiaryAppState`, `PersonCard` 등 |
| 5 | 내부 상태는 `val` | `PersonMainViewModel`, `PersonDetailViewModel`, `MemoryMainViewModel`, `MemoryDetailViewModel`의 `private var` 5개 |
| 6 | 본문에서 조회하지 않음 | `PersonMainRoute`, `MemoryMainRoute`, `MemoryDetailRoute`, `MemoryUpdateRoute`. `MemoryMainViewModel`은 `init`에서도 같은 목록을 불러옴 |
| 6 | 돌아왔을 때 갱신 | 추억 상세에서 수정·삭제하고 사람 상세로 돌아오면 `PersonDetailViewModel`이 추억 목록을 다시 불러오지 않음 |
| 6 | 성공을 확인하고 닫음 | `PersonAddRoute`, `PersonUpdateRoute`, `PersonDetailRoute`, `MemoryAddRoute`, `MemoryUpdateRoute`, `MemoryDetailRoute`가 저장·삭제를 요청하고 바로 닫음 |
| 6 | 문자열 리소스 | 한글 문자열을 직접 쓴 곳 9개 파일 21줄(미리보기 제외) |
| 6 | 테마의 색과 글자 모양 | `IndiaryApp`의 글자 크기와 굵기, `PersonCard`·`MemoryCard`·`TextButton.kt`의 `Color.White`, `MemoryAddScreen`·`MemoryUpdateScreen`의 `Color.Red` |
| 7 | 공개 범위 | 다른 모듈에서 쓰지 않는데 공개된 선언이 여러 모듈에 있음. `feature`에는 ViewModel을 빼고 23개(`PersonDetailRoute`, `MemoryWithDialog`, `PERSON_ID` 등) |
| 7 | `!!` | `feature` 5개 파일 6곳, `ListLiveData` 4곳 |
| 7 | 와일드카드 import | `PersonDAO`, `MemoryDAO`, `PersonMainScreen`, `PersonMainViewModel` |
| 9 | `feature` 간 의존 | `feature:person` → `feature:memory`. 1단계 7번 작업에서 제거 |
| 10 | 검증을 `core:domain`에 한 번만 둠 | 생년월일 형식 검사가 `PersonAddScreen`, `PersonUpdateScreen`, `PersonDetailViewModel`에 반복됨 |
| 10 | 추가와 수정에 똑같이 적용 | 이름의 공백 검사가 `PersonUseCase`의 추가에만 있고 수정에는 없음 |
| 10 | 검증을 `core:domain`에 둠 | 추억의 제목과 날짜 검사가 `MemoryAddScreen`, `MemoryUpdateScreen`에만 있음 |
| 10 | 예외 처리 | `PersonUseCase`의 `InvalidPersonException`을 `PersonAddViewModel`에서 처리하지 않음 |
| 10 | 변환을 함수 하나로 둠 | `PersonRepositoryImpl`, `MemoryRepositoryImpl`이 추가·수정·삭제에서 Entity를 각각 직접 만듦 |
| 11 | 리소스를 한 모듈에만 둠 | 문자열 63개, 문자열 배열 1개, 이미지 13개가 여러 모듈에 있음. `DeletePerson`, `DeleteMemory`는 `app`과 `core:designsystem`의 문구가 다름 |
| 11 | 한 기능에서만 쓰는 리소스 위치 | 한 `feature`에서만 쓰는 문자열 26개와 문자열 배열 1개가 `core:designsystem`에 있음 |
| 12 | 미리보기 이름 | `IndiaryNavigationBarPreview`, `MemoryDeleteDialogPrv`, `PersonDeletePrev` 등 |
| 12 | 문자열 이름 | `hello_blank_fragment`, `clear`, `favorite` |
| 12 | 경로 상수 이름 | `personMainRoute` 등 8개와 `splash` |

---

## 참고한 공식 문서

- 안드로이드 아키텍처 권장 사항: https://developer.android.com/topic/architecture/recommendations
- 모듈화 패턴: https://developer.android.com/topic/modularization/patterns
- Compose 상태 끌어올리기: https://developer.android.com/develop/ui/compose/state-hoisting
- Compose 부수 효과: https://developer.android.com/develop/ui/compose/side-effects
- 코루틴 권장 사항: https://developer.android.com/kotlin/coroutines/coroutines-best-practices
- 라이브러리 모듈의 리소스 충돌: https://developer.android.com/studio/projects/android-library
- Room 마이그레이션: https://developer.android.com/training/data-storage/room/migrating-db-versions
- Kotlin 코딩 규칙: https://kotlinlang.org/docs/coding-conventions.html
