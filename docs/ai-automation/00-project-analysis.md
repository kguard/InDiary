# 0단계: InDiary 현황 분석

- 분석 기준 커밋: `850c3f86b0c886792c6679ab00d1124b103e721c` (main, "[refactor] v.1.1.2 출시", 2026-07-28)
- 분석 방법: 저장소 파일과 Git 기록을 읽어 확인. 빌드와 앱 실행은 하지 않음
- 변경 규칙: 자동화 도입 이전 상태를 보존하는 문서다. 내용을 수정하지 않는다. 사실 오류는 사용자 승인 후 정정하고 정정 내역을 문서 끝에 남긴다. 이후 분석은 새 문서로 작성한다(`plan.md` 7.1)

## 1. 프로젝트 구성

| 항목 | 현재 상태 |
|---|---|
| 모듈 | 11개: `app`, `core`(common, data, database, designsystem, domain, model, network, ui), `feature`(memory, person) |
| 빌드 설정 | `build-logic` Convention Plugin 8개, Version Catalog(`gradle/libs.versions.toml`) |
| 버전 | AGP 8.11.1, Kotlin 2.1.20, Gradle 8.13, Compose BOM 2025.04.01, Room 2.7.1, Hilt 2.56 |
| SDK | minSdk 29, targetSdk 36 |
| 앱 버전 | versionCode 5, versionName 1.1.2 |
| 코드 규모 | main 소스 Kotlin 파일 63개, 약 5,400줄 |
| UI | Compose. XML 레이아웃 0개, Fragment 0개 |
| 진입 Activity | `com.kguard.indiary.compose.MainComposeActivity` |

## 2. 모듈 의존 관계

| 모듈 | 의존하는 프로젝트 모듈 |
|---|---|
| core:model | 없음 |
| core:common | 없음 |
| core:designsystem | 없음 |
| core:network | 없음(소스 파일 없음) |
| core:database | core:model |
| core:data | core:database, core:model |
| core:domain | core:data, core:model |
| core:ui | core:designsystem, core:domain, core:model |
| feature:*(convention plugin) | core:model, core:ui, core:designsystem, core:data, core:common, core:domain |
| feature:person | feature:memory (직접 의존) |
| app | feature:person, feature:memory, core 7개 |

- 위 표는 각 모듈 빌드 파일과 convention plugin에 선언된 프로젝트 모듈 의존만 나타낸다. 외부 라이브러리 의존은 포함하지 않는다.
- 현재 구조(사실)와 설계 판단을 구분한다.
  - 사실: `core:domain`이 `core:data`의 Repository를 사용한다.
  - 판단: 이 방향은 Now in Android와 같은 구조이므로 위반으로 보지 않는다. 설계 의도는 개발자 확인 사항이다.
  - 사실: `feature:person`이 `feature:memory`에 직접 의존한다.
  - 판단: ADR-0001에서 해소하기로 결정했다.

## 3. 테스트와 품질

| 항목 | 현재 상태 |
|---|---|
| 테스트 | 실질적인 테스트 0개. 테스트 파일 17개가 모두 프로젝트 생성 시 자동 생성된 예제(`ExampleUnitTest` 9개, `ExampleInstrumentedTest` 8개) |
| 테스트 라이브러리 | JUnit4, kotlin-test(feature convention plugin), AndroidX Test, Espresso만 있음. MockK, Turbine, Robolectric 없음 |
| 정적 분석 | Detekt, ktlint 없음 |
| 아키텍처 검사 | Konsist 없음 |
| 커버리지 | 미측정(측정 도구 없음) |
| AI 지침 파일 | 저장소에 `AGENTS.md`, `CLAUDE.md` 없음 |

## 4. CI/CD와 배포

| 항목 | 현재 상태 |
|---|---|
| CI | 저장소에 CI 설정 파일 없음(`.github` 디렉터리 없음). 저장소 밖에서 설정하는 외부 CI 사용 여부는 확인 필요 |
| 배포 자동화 | 저장소에 Fastlane 설정 없음 |
| 서명·배포 | 저장소에 서명 설정과 배포 자동화 설정이 없음. 실제 서명·업로드 방법은 저장소만으로 확인할 수 없으므로 다음 배포 때 기록(`00-baseline.md` 3.8) |
| 운영 모니터링 | 저장소에 Firebase·Crashlytics 등 운영 모니터링 연동 설정 없음 |

## 5. Git

| 항목 | 현재 상태 |
|---|---|
| 원격 저장소 | `github.com/kguard/InDiary` |
| 커밋 | 86개(2022-08-24 ~ 2026-07-28), 2025년 이후 11개 |
| 브랜치 | main, develop, release, compose |
| 태그 | 없음 |

## 6. 발견 사항

| 번호 | 내용 | 처리 |
|---|---|---|
| 1 | `feature:person`의 `PersonDetailScreen`이 `feature:memory`의 `MemoryMainScreen`을 화면 안에 넣어 사용. `MemoryMainScreen`은 ViewModel을 쓰지 않고, 삭제 다이얼로그 표시와 밀기 동작의 화면 상태를 안에 둔다. `core:ui`의 `MemoryCard`와 같은 모듈의 `MemoryDeleteDialog`(core:designsystem, core:model만 사용)를 씀 | ADR-0001: 목록 Composable과 삭제 다이얼로그를 `core:ui`로 이동하고 의존 제거 |
| 2 | 사용하지 않는 것으로 보이는 설정: viewBinding, dataBinding, Safe Args 플러그인, navigation-fragment, navigation-ui, feature convention plugin의 livedata 의존성 | 1단계에서 회귀 테스트 작성 후 하나씩 제거하며 빌드·테스트로 확인 |
| 3 | 빈 모듈 `core:network`, settings에 등록되지 않은 `core/core` 디렉터리 | 1단계에서 정리 여부 결정 |
| 4 | `.DS_Store`가 `.gitignore`에 없음 | 1단계에서 추가 |
| 5 | Manifest에 `READ_MEDIA_AUDIO` 권한이 선언되어 있음. 앱 기능(사람·추억·사진 기록)과의 관계 확인 필요 | 1단계에서 사용처 확인 |
| 6 | 운영 모니터링 도구 없음 | 7단계에서 도구 선택. 도입 전 오류 로그의 개인 정보 포함 여부 검토 |

## 7. 병렬 개발 가능 범위

feature convention plugin이 모든 feature 모듈에 `core:model`, `core:ui`, `core:designsystem`, `core:data`, `core:common`, `core:domain`을 함께 추가한다. 따라서 이 core 모듈을 바꾸는 작업은 모든 feature에 영향을 준다.

| 작업이 바꾸는 범위 | 병렬 실행 |
|---|---|
| `feature:person` 안에서만 | `feature:memory` 안에서만 바꾸는 작업과 병렬 가능(ADR-0001로 직접 의존을 끊은 뒤) |
| `feature:memory` 안에서만 | `feature:person` 안에서만 바꾸는 작업과 병렬 가능(ADR-0001 이후) |
| `core:model`, `core:designsystem`, `core:ui`, `core:domain`, `core:data`, `core:common` | 초기 정책은 순차 실행. 먼저 병합한 뒤 이 모듈을 쓰는 feature 작업 시작. 3단계 이후 변경 파일과 공개 인터페이스 변경 여부를 분석해 내부 구현만 바뀌는 작업은 병렬 허용 |
| `core:database`(Room 스키마) | 한 번에 하나만 실행. 스키마 버전 번호 충돌 방지, 마이그레이션은 사람 승인 |
| `build-logic`, `gradle/libs.versions.toml` | 순차 실행. 모든 모듈의 빌드 설정에 영향 |

현재 feature가 2개라 기능 단위 병렬화의 폭은 작다. 기능이 늘어나 feature 모듈이 추가될수록 병렬 가능한 작업이 늘어난다.

빌드 자원: `gradle.properties`의 Gradle 힙 설정은 2GB(`-Xmx2048m`)다. Gradle 데몬은 호환되는 유휴 데몬이 있으면 재사용하지만, 동시에 실행 중인 빌드 수만큼 데몬이 필요하다. 동시 빌드 2개를 초기 정책으로 두고 실제 메모리 사용량을 측정해 조정한다.

GitHub: 저장소는 공개, 개인 계정(`kguard`) 소유다. 브랜치 보호는 사용할 수 있고, merge queue는 사용할 수 없다(`project.md` 4절).

## 8. 반복 업무 후보

| 업무 | 자동화 단계 |
|---|---|
| 빌드·테스트·정적 분석 확인 | 1~2단계 |
| 버전 코드·이름 갱신, 서명, 업로드 | 7단계 |
| README 버전 이력 갱신 | 2단계 이후 문서 자동화 |
| 의존성 버전 업데이트(커밋 기록상 반복 작업) | 2단계 이후 |

## 정정 내역

- 2026-12-29 사용자 승인으로 정정: 6절 1번의 `MemoryMainScreen` 설명 "상태 없는 Composable"이 기준 커밋의 코드와 달라, 화면 상태를 안에 둔다는 내용으로 바꿈.
