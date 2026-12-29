# ADR-0001: feature 모듈 간 직접 의존 금지

- 상태: 승인
- 날짜: 2026-12-19
- 승인 근거: 2026-12-19 개발자 검토에서 "feature 모듈 간 구현에 대한 직접 의존은 금지하는 방향으로 진행" 결정
- 변경 규칙: 승인된 ADR의 결정 내용은 수정하지 않는다. 결정을 바꾸려면 새 ADR을 작성하고, 이 문서의 상태만 "대체됨(ADR 번호)"으로 바꾼다(`plan.md` 7.1)
- 정정 내역: 2026-12-29 개발자 승인으로 정정. 배경의 `MemoryMainScreen` 설명 "상태를 갖지 않는 Composable"이 코드와 달라, 화면 상태를 안에 둔다는 내용으로 바꿈. 결정 내용은 바꾸지 않음

## 배경

`feature:person`이 `feature:memory`에 직접 의존한다. `PersonDetailScreen`의 두 번째 탭이 `feature:memory`의 `MemoryMainScreen`을 화면 안에 그대로 넣어 사용하기 때문이다.

- `MemoryMainScreen`은 ViewModel을 쓰지 않고, 삭제 다이얼로그 표시와 밀기 동작의 화면 상태를 안에 둔다. 추억 목록과 클릭·슬라이드 콜백은 매개변수로 받는다.
- 내부에서 `core:ui`의 `MemoryCard`와 같은 모듈의 `MemoryDeleteDialog`를 사용한다.
- `MemoryDeleteDialog`는 `core:designsystem`과 `core:model`만 사용한다.

feature끼리 직접 의존하면 한 기능의 변경이 다른 기능의 빌드와 동작에 영향을 준다. 기능별로 모듈을 나눈 목적과 맞지 않는다.

## 검토한 대안

| 대안 | 내용 | 판단 |
|---|---|---|
| 현재 구조 유지 | feature 간 직접 의존 허용 | 기능 간 결합이 남아 제외 |
| api/impl 분리 | Now in Android 방식. 각 feature를 `api`(내비게이션 키)와 `impl`로 나누고 `impl`은 다른 feature의 `api`만 의존 | `api` 모듈에는 내비게이션 키만 들어가므로, 다른 feature의 UI를 화면에 넣어 쓰는 이번 경우를 해결하지 못함. feature 2개를 모듈 4개(api 2개, impl 2개)로 나누는 것은 현재 규모에 비해 과함 |
| Slot API로 UI 주입 | `PersonDetailScreen`이 추억 목록 Composable을 매개변수(`@Composable () -> Unit`)로 받고, app 모듈이 `feature:memory`의 화면을 넣어 줌 | 의존을 끊을 수 있지만, 두 feature가 같은 목록 UI를 쓰는 구조는 그대로라 공통 UI를 한곳에 두는 쪽이 단순함. 화면 조합이 feature마다 달라지는 경우 다시 검토 |
| 공통 UI를 core:ui로 이동 | 목록 Composable과 삭제 다이얼로그를 `core:ui`로 옮기고 두 feature가 함께 사용 | 선택 |

## 결정

- `MemoryMainScreen`의 목록 부분과 `MemoryDeleteDialog`를 `core:ui`로 옮기고 `feature:person` → `feature:memory` 의존을 제거한다.
- `core:ui`로 옮기는 컴포넌트는 다음 조건을 지킨다.
  - 특정 feature의 ViewModel에 의존하지 않는다
  - 화면 이동 처리를 포함하지 않는다
  - 비즈니스 로직을 포함하지 않는다
  - 상태와 이벤트는 매개변수로 전달받는다
- 검사는 두 가지로 한다.
  - Konsist: feature 모듈의 Kotlin 코드가 다른 feature 모듈의 패키지를 import하지 않는지 검사
  - Gradle 모듈 의존 검사: feature 모듈의 빌드 설정에 다른 feature 모듈이 의존성으로 선언되지 않았는지 검사. Konsist는 Kotlin 코드만 보므로, import는 없지만 빌드 파일에 남아 있는 모듈 의존은 잡지 못한다. 검사 방법(Gradle 검사 태스크 또는 의존성 분석 플러그인)은 1단계에서 정한다
- 화면 이동 때문에 api 모듈을 도입하게 되면 규칙을 "다른 feature의 api 모듈만 허용"으로 바꾸고 새 ADR을 작성한다.

## 진행 조건

1단계에서 핵심 기능 회귀 테스트를 먼저 작성한 뒤 진행한다. 변경 전후 빌드 시간과 테스트 결과를 비교해 기록한다.
