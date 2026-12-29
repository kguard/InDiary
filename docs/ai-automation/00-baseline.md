# 0단계: 최초 기준선

자동화 도입 이전 상태를 보존하는 기준선이다.

**변경 규칙** (`plan.md` 7.1)

- 측정 결과는 추가만 한다. 기록된 결과는 교체하거나 삭제하지 않는다.
- 측정 도구나 환경이 바뀌면 같은 커밋을 새 조건에서 다시 측정해 별도 기준선으로 추가한다.
- 측정 오류가 확인되면 기존 기록을 지우지 않고 5절의 정정 절차를 따른다.
- 측정 절차(3절)를 바꾸려면 사용자 승인을 받고, 바뀐 절차로 측정한 결과는 별도 기준선으로 기록한다.

## 1. 기준 커밋

| 항목 | 값 |
|---|---|
| 커밋 | `850c3f86b0c886792c6679ab00d1124b103e721c` |
| 버전 | 1.1.2 (versionCode 5) |
| 태그 | `baseline-v1.1.2` |

## 2. 측정 환경 (측정 전에 기록)

빌드 머신은 기기 없이 하는 측정 전에, 나머지 항목은 실기기 측정 전에 기록한다.

| 항목 | 값 |
|---|---|
| 측정 기기 | (모델명만 기록. 시리얼 번호 등 고유 식별자는 기록하지 않음) |
| OS 버전 | |
| 측정 대상 앱 | Play 스토어에서 설치한 InDiary. `adb shell dumpsys package com.kguard.indiary`에서 대상 사용자에 설치되어 있고 versionCode가 5(versionName 1.1.2)인지 확인. 다르면 3절 첫머리의 대체 빌드를 쓴다 |
| 대상 사용자 ID | 측정 전용 기기면 0, 보조 사용자 프로필이면 `adb shell pm list users`에 나온 그 프로필의 ID(3.0) |
| 빌드 머신 | Mac14,2 (Apple M2), 메모리 16GB, macOS 27.3 (26C62), Gradle 실행 JDK: Microsoft OpenJDK 21.0.10 (Gradle 8.13은 JDK 25에서 실행되지 않아 21로 고정) |
| 테스트 데이터 | dataset-v1 (아래 3.0절의 스크립트로 자동 입력, 실제 개수 기록) |
| 기기 조건 | 충전 상태, 발열 상태, 기타 앱 종료 여부 |

## 3. 측정 절차

모든 항목은 개별 원본 측정값, 평균, 중앙값, 표준편차를 기록한다. 비교 기준은 중앙값이다.

| 구분 | 항목 | 0단계에서 |
|---|---|---|
| 기기 없이 측정 | 빌드 시간(3.1), 앱 크기(3.2) | 측정 |
| 기록만 | 테스트 현황(3.6) | 기록 |
| 실기기 측정 | 테스트 데이터 준비(3.0), 앱 실행 시간(3.3), 메모리(3.4), 스크롤(3.5) | 선택 |

- 실기기 항목은 0단계에서 측정하지 않아도 된다. 성능은 같은 도구로 잰 값끼리만 비교하므로(`plan.md` 6.4), 릴리즈 후보와 비교할 기준값은 6단계에서 릴리즈 후보 측정 도구(앱 실행 시간과 스크롤은 Macrobenchmark)를 도입할 때 기준 커밋을 그 도구로 측정해 만든다(3.3, 3.6).
- 그 전에 개발자가 원하면 기기를 연결해 아래 adb 절차로 측정할 수 있다. 이 값도 최초 기준선(`baseline_kind: initial`)으로 기록하고 `conditions`에 adb로 측정했다고 남긴다. 측정 도구가 달라 릴리즈 후보와 비교하는 데는 쓰지 않는 참고값이다. 측정하지 않은 동안 4절에는 `not_measured`로 둔다.
- adb로 측정할 때 Play 스토어 버전이 1.1.2가 아니면, 기준 커밋에서 만든 release 빌드를 `apksigner`로 디버그 키 서명해 측정 전용 기기에 설치한다. 기준 커밋의 빌드 설정은 바꾸지 않는다. Play 스토어 버전이 설치된 기기에는 서명이 달라 설치되지 않고, 패키지 서명은 기기의 모든 사용자에게 같이 적용되므로 보조 프로필로도 피할 수 없다. 대체 빌드로 측정한 사실은 측정 기록의 `conditions`에 남기고 별도 기준선으로 기록한다.

### 3.0 테스트 데이터 준비

테스트 데이터는 손으로 입력하지 않고 스크립트로 자동 입력한다. 같은 데이터를 언제든 다시 만들 수 있어야 측정을 반복할 수 있기 때문이다.

- 측정 대상은 Play 스토어에서 설치한 v1.1.2(또는 3절 첫머리의 대체 빌드)다. 둘 다 디버그 불가능한 release 빌드라 `run-as`로 앱 DB에 직접 데이터를 넣을 수 없다. 기준 커밋의 코드를 바꾸지 않기 위해 데이터 입력 코드도 앱에 추가하지 않는다.
- 그래서 앱 화면을 조작하는 UI 자동화로 입력한다(Maestro 또는 `adb shell input` 스크립트). 이 스크립트는 6단계 Maestro 회귀 테스트로 이어서 쓴다.
- 사진은 샘플 이미지를 대상 사용자의 기기 사진 목록에 등록한 뒤, 자동화 스크립트가 앱의 사진 선택 화면에서 고른다. 등록 방법은 대상 사용자에 따라 다르다.
  - 측정 전용 기기(사용자 ID 0): `adb push`로 사진 폴더에 넣고 미디어 스캔을 실행한다.
  - 보조 사용자 프로필: `adb`는 항상 시스템 사용자(ID 0)로 실행되어 `/sdcard` 같은 경로가 시스템 사용자의 저장소를 가리키고, Android 9부터는 보조 사용자의 `/sdcard` 경로 접근이 막혀 `adb push`를 쓸 수 없다. 대신 content provider(MediaStore)를 통해 등록한다. `content` 명령의 `--user` 옵션으로 등록하는 스크립트를 측정 전에 시험한다.
  - 등록 후 대상 사용자의 사진 선택 화면에 샘플 이미지가 보이는지 확인한다. 등록에 실패하면 사진 없는 데이터로 측정하고 사진 관련 항목은 `not_measured`로 기록한다.
- 데이터 규모는 측정에 의미 있는 최소한으로 정한다(예: 목록 스크롤이 가능한 수). 실제 개수, 스크립트 경로와 버전을 측정 환경에 기록한다.
- 같은 데이터를 재현하기 위해 다음을 저장소에 함께 보관한다.
  - 입력 스크립트(`docs/ai-automation/metrics/dataset-v1/`)
  - 입력할 값 목록 파일(사람 이름, 나이, 메모, 추억 제목, 날짜 등). 실제 개인 정보가 아닌 가상 값만 쓴다
  - 샘플 이미지. 직접 생성한 이미지나 라이선스가 명확한 이미지만 쓰고, 개인 사진은 쓰지 않는다
  - 위 파일들의 해시. 데이터가 바뀌면 dataset 버전을 올린다(dataset-v2)
- 입력 순서도 고정한다. 목록 정렬이 입력 순서나 날짜에 따라 달라질 수 있기 때문이다.
- 시스템 사진 선택 화면 자동화가 안정적으로 되지 않으면, 사진이 없는 데이터로 측정하고 사진 관련 항목은 `not_measured`로 기록한다.
- 데이터 입력 전에 앱 데이터를 초기화한다. 초기화는 대상 사용자의 InDiary 데이터를 모두 지우므로 아래 규칙을 지킨다.

**측정 기기와 대상 사용자**

- 측정 전용 기기를 우선 쓴다. 없으면 개인 데이터가 없는 보조 사용자 프로필을 만들어 쓰고, 그 프로필에 Play 스토어 버전을 설치한다. 보조 프로필에 Google 계정으로 로그인하지 않아도, `adb shell pm install-existing --user <대상 사용자 ID> com.kguard.indiary`로 주 사용자에 설치된 같은 APK를 설치할 수 있다.
- 대상 사용자 ID를 정해 측정 환경(2절)에 기록한다.
- 사용자를 받는 adb 명령에는 모두 `--user <대상 사용자 ID>`를 붙인다(`pm clear`, `am start`, `am force-stop`). 특히 `pm clear`는 `--user`가 없으면 현재 화면의 사용자가 아니라 시스템 사용자(ID 0)의 데이터를 지운다. 보조 프로필로 전환해 둔 상태에서도 주 사용자의 개인 기록이 지워질 수 있다.
- 초기화 명령: `adb shell pm clear --user <대상 사용자 ID> com.kguard.indiary`

**초기화 전 검증** (스크립트로 확인하고, 하나라도 실패하면 초기화와 측정을 중단한다)

1. `adb devices`에 연결된 기기가 1대뿐이고, 그 기기가 측정 기기와 같다. 기기 시리얼은 저장소에 기록하지 않고 측정하는 맥의 환경 변수로만 둔다.
2. 보조 프로필을 쓰면 대상 사용자 ID가 0이 아니고, `adb shell am get-current-user` 결과와 같다.
3. `adb shell dumpsys package com.kguard.indiary`에서 대상 사용자에 앱이 설치되어 있고 versionCode가 5다.

**보조 프로필에서 측정할 때**

- 측정 전에 주 사용자의 InDiary 프로세스를 `adb shell am force-stop --user 0 com.kguard.indiary`로 종료한다. 프로세스만 종료하고 데이터는 지우지 않는다.
- 측정 중 프로세스 확인과 메모리 측정은 대상 사용자의 프로세스만 본다(3.3, 3.4).

### 3.1 빌드 시간 (gradle-profiler)

| 시나리오 | 내용 | 반복 |
|---|---|---|
| Clean | `clean` 후 `assembleDebug` | 워밍업 2회 + 측정 10회 |
| Incremental (비 ABI 변경) | gradle-profiler `apply-non-abi-change-to`로 `feature/memory/src/main/kotlin/com/kguard/indiary/feature/memory/viewmodel/MemoryMainViewModel.kt` 변경 후 `assembleDebug` | 워밍업 2회 + 측정 10회 |
| Incremental (ABI 변경) | gradle-profiler `apply-abi-change-to`로 같은 파일 변경 후 `assembleDebug` | 워밍업 2회 + 측정 10회 |
| No-op | 변경 없이 `assembleDebug` | 워밍업 2회 + 측정 10회 |

- 변경 대상 파일과 시나리오 파일(`docs/ai-automation/metrics/build.scenarios`)을 고정해 저장소에 보관한다. 대상 파일을 바꾸면 결과는 별도 기준선으로 기록한다.
- Gradle 빌드 캐시와 configuration cache 사용 여부를 측정 조건에 기록한다.
- 빌드 시간은 같은 빌드 머신에서 잰 값끼리만 비교한다(`plan.md` 6.4). 이후 비교 측정도 2절에 기록한 맥에서 한다. 빌드 머신이 바뀌면 기준 커밋을 새 머신에서 다시 측정해 별도 기준선으로 추가한다.

#### 워밍업 10회 측정 (2026-12-20 추가, 별도 기준선)

위 표의 절차(워밍업 2회, `scenario_id` `…-v1`)는 그대로 두고, 같은 시나리오 4개를 워밍업 10회 + 측정 10회로 측정하는 절차를 별도 기준선으로 추가한다.

- 추가 이유: 워밍업 2회 측정에서 Incremental 2종과 No-op의 값이 측정 회차마다 계속 줄었다(앞 5회 대비 뒤 5회 중앙값 8~19% 감소). 데몬·JVM·캐시의 워밍업이 끝나기 전에 측정이 시작된 것으로 추정하며, 원인은 확정하지 않았다.
- 워밍업 2회 기록은 정해진 절차대로 측정한 값이므로 측정 오류로 보지 않고 그대로 보존한다.
- 시나리오 파일: `docs/ai-automation/metrics/build-warmup10.scenarios`. `build.scenarios`와 시나리오 내용은 같고 워밍업 횟수만 다르다. 기록의 `scenario_id`는 `…-v2`로 구분한다.
- 실행:
  1. `docs/ai-automation/metrics/measure-build-time.sh docs/ai-automation/metrics/baseline-v1.1.2/raw-warmup10-run1 docs/ai-automation/metrics/build-warmup10.scenarios`
  2. `python3 docs/ai-automation/metrics/make-records.py docs/ai-automation/metrics/baseline-v1.1.2 --raw-dir docs/ai-automation/metrics/baseline-v1.1.2/raw-warmup10-run1 --scenario-version v2`
- 측정 환경 기록:
  - 전원 연결 여부와 발열 상태: 측정 스크립트가 측정 전후의 `pmset -g batt`, `pmset -g therm` 출력을 환경 기록에 남긴다. 빌드 머신이 팬 없는 MacBook Air(M2, 2022)라 발열에 따른 성능 변화를 확인해야 한다.
  - 다른 앱 종료 여부: 측정자가 4절 비고에 적는다.
- 이상 징후 확인: 시나리오마다 ① 측정 앞 5회와 뒤 5회의 중앙값 변화율, ② 측정 10회 전체의 변동계수(표준편차 ÷ 평균)를 계산한다.
  - 초기 확인 기준은 ① 5% 이하, ② 10% 이하다. 검증된 기준이 아닌 초기 운영값이며, 합격 조건이 아니라 확인이 필요한지를 정하는 기준이다.
  - 기준을 넘으면 원본 측정값과 측정 환경을 분석하고, 필요하면 같은 조건으로 추가 측정한다.
  - 측정 결과를 통과시키려고 기준을 바꾸지 않는다. 기준 조정은 반복 측정 결과가 쌓인 뒤 근거와 함께 한다.
- 추가 측정: 실행마다 결과 폴더를 따로 두고(`raw-warmup10-run2`, …), 모든 실행을 JSON으로 기록한다(`make-records.py`의 `--seq`를 올린다). 결과가 좋은 실행만 남기지 않는다.
- 비교 기준선 채택: 사용자가 결과를 확인하고 정한다. 채택한 실행과 그 이유를 4절 비고에 적는다. 채택 전까지 빌드 시간의 비교 기준선은 정해지지 않은 상태로 둔다.

### 3.2 앱 크기

| 항목 | 명령 |
|---|---|
| APK | `./gradlew assembleRelease` 결과 파일 크기 |
| AAB | `./gradlew bundleRelease` 결과 파일 크기 |

- 저장소에 서명 설정이 없으므로 서명 전 파일 크기를 기록한다. Play 스토어에서 사용자가 받는 크기와는 다르다는 점을 측정 조건에 적는다.

### 3.3 앱 실행 시간 (adb)

실행 유형은 프로세스와 Activity의 상태로 구분한다.

| 유형 | 프로세스 | Activity | 측정 전 준비 | 명령 | 반복 |
|---|---|---|---|---|---|
| Cold Start | 새로 생성 | 새로 생성 | 없음(`-S`가 기존 프로세스를 종료) | `adb shell am start --user <대상 사용자 ID> -S -W -n com.kguard.indiary/.compose.MainComposeActivity`의 TotalTime | 10회 이상 |
| Hot Start | 유지 | 기존 Activity 재사용 | 앱 실행 후 홈 버튼으로 백그라운드 전환 | `-S` 없이 같은 명령 | 10회 이상 |
| Warm Start | 유지 | 다시 생성 | 개발자 옵션 "활동 보관 안함"을 켜고(`adb shell settings put global always_finish_activities 1`) 홈 버튼으로 백그라운드 전환. 측정 완료 또는 실패 시 측정 전 설정값으로 복원 | `-S` 없이 같은 명령 | 10회 이상 |

- Android 12부터는 첫 화면(런처 Activity)에서 뒤로 가기를 눌러도 Activity가 종료되지 않고 백그라운드로 이동한다. 그래서 뒤로 가기로는 Warm Start 조건을 만들 수 없어 위 방법을 쓴다.
- "활동 보관 안함"은 기기 전체 앱의 Activity 생명주기에 영향을 준다. Warm 측정 전에 `adb shell settings get global always_finish_activities`로 기존 값을 저장하고, 측정이 끝나거나 중간에 실패해도 반드시 그 값으로 복원한다. 측정 스크립트는 종료 시 복원을 항상 실행하는 구조(`trap` 등)로 작성한다.
- 이 방법으로 측정했다는 사실을 측정 기록의 `conditions`에 남긴다.
- Hot·Warm 측정 직전에 `adb shell ps -A -o USER,PID,NAME`에서 대상 사용자의 InDiary 프로세스(USER가 `u<대상 사용자 ID>_`로 시작)가 살아 있는지 확인한다. 프로세스가 없으면 Cold Start가 되므로 그 측정값은 버린다.
- Hot 측정 직전에는 `adb shell dumpsys activity activities`에 `MainComposeActivity`가 남아 있는지, Warm 측정 직전에는 남아 있지 않은지 확인한다.
- **한계**: 위 확인은 측정 직전 상태만 보여 준다. release 앱에는 계측 코드가 없어, 실행 중 Activity가 실제로 다시 생성됐는지를 adb만으로 확정할 수 없다. 그래서 adb로 측정한 Hot·Warm 값은 `conditions`에 "실행 유형 간접 확인"으로 표시한다. adb 측정값은 릴리즈 후보와 비교하지 않는 참고값이고(3절 첫머리), 6단계 Macrobenchmark의 실행 유형 지정 측정으로 비교용 기준선을 추가한다.
- 조건을 확인할 수 없는 유형은 측정을 보류하고 `status: not_measured`로 기록한다.

### 3.4 메모리

정해진 시나리오(메인 목록 → 사람 상세 → 추억 상세)를 실행하고, 마지막 화면 진입 후 **10초 대기**한 뒤 `adb shell dumpsys meminfo <대상 사용자 InDiary 프로세스의 PID>`의 TOTAL PSS를 기록한다. 5회. 회차마다 Cold Start로 시작한다.

### 3.5 스크롤

| 조건 | 값 |
|---|---|
| 화면 | 메인 화면 추억 탭 목록 |
| 데이터 | dataset-v1 |
| 스크롤 | `adb shell input swipe 540 1600 540 400 300`을 10회(화면 해상도에 맞춰 좌표 기록) |
| 측정 | 시작 전 `adb shell dumpsys gfxinfo com.kguard.indiary reset`, 끝난 뒤 `dumpsys gfxinfo`의 Janky frames 비율. 보조 프로필이면 주 사용자의 InDiary 프로세스가 종료된 상태에서 측정 |
| 반복 | 5회, 회차마다 Cold Start로 시작 |

### 3.6 지금 측정하지 않는 항목

| 항목 | 현재 기록 | 측정 시점 |
|---|---|---|
| 사진 로딩 시간 | 미측정(신뢰할 수 있는 수동 측정 방법 없음) | 6단계 Macrobenchmark 도입 후 이 커밋을 재측정 |
| 정적 분석 경고 수, 복잡도 | 미측정(도구 없음) | 1단계 Detekt 적용 후 이 커밋에 실행 |
| 테스트 커버리지 | 미측정(측정 도구 없음) | 1단계 Kover 적용 후 이 커밋에 실행 |
| 실질적인 테스트 수 | 0개 | — |
| 자동 생성 예제 테스트 파일 | 17개 | — |

- 1단계에서 이 커밋을 측정할 때는 기준 커밋을 별도 worktree로 체크아웃하고, 1단계와 같은 도구 설정만 적용해 실행한다. 앱 코드는 바꾸지 않는다.
- 실행(정적 분석, 커버리지):
  1. `docs/ai-automation/metrics/measure-quality.sh docs/ai-automation/metrics/baseline-v1.1.2/raw-quality`
  2. `python3 docs/ai-automation/metrics/make-records.py docs/ai-automation/metrics/baseline-v1.1.2 --raw-dir docs/ai-automation/metrics/baseline-v1.1.2/raw-quality`

#### 품질 기준 설정으로 다시 측정 (2026-12-29 추가, 별도 기준선)

위 절차(도구 기본 설정, `scenario_id` `…-v1`)는 그대로 두고, `quality-standards.md`의 검사 설정으로 같은 커밋을 측정하는 절차를 별도 기준선으로 추가한다.

- 추가 이유: 1단계 4번 작업에서 Detekt 규칙과 커버리지 제외 대상을 바꿨다. 앱 코드가 같아도 값이 달라지므로 기본 설정으로 잰 값과 비교할 수 없다(`quality-standards.md` 6절).
- 기록의 `scenario_id`는 `…-v2`로 구분한다. 같은 설정으로 측정한 이후 값은 이 기준선과 비교한다.
- 경고 수는 기존 경고 목록을 적용하지 않은 전체 수다. 중복률과 테스트 실행 시간은 이때 처음 측정한다.
- 실행(`1198711`은 검사 설정을 추가한 커밋):
  1. `TOOLS_COMMIT=1198711 docs/ai-automation/metrics/measure-quality.sh docs/ai-automation/metrics/baseline-v1.1.2/raw-quality-v2`
  2. `python3 docs/ai-automation/metrics/make-records.py docs/ai-automation/metrics/baseline-v1.1.2 --raw-dir docs/ai-automation/metrics/baseline-v1.1.2/raw-quality-v2 --scenario-version v2`

### 3.7 개발 생산성

다음 작업 1~2개를 자동화 없이 진행하며 `plan.md` 6.7의 항목으로 기록한다. 자동화 이전 작업이므로 AI 실행 시간, 승인 대기 시간, 자동화 성공률, AI 사용 비용, 개발자 개입 횟수, 개발자 검토 발견 결함은 해당 없음으로 둔다. 이 기록은 초기 참고 자료이며, 이후 비슷한 유형·규모의 작업 표본을 계속 쌓아 비교한다. `plan.md` 7.2에 따라 0단계 완료 조건은 아니다.

| 작업 | 유형 | 규모 | 시작 | 종료 | 전체 소요 시간 | 직접 작업 시간 | 검토 시간 | 재작업 횟수 | 병합 후 결함 |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

### 3.8 배포

다음 버전을 지금 방식대로 배포하며 기록한다.

| 단계 | 소요 시간 |
|---|---|
| 버전 코드·이름 변경 | |
| 릴리즈 빌드와 서명 | |
| 스토어 업로드와 출시 노트 작성 | |
| 전체 | |

## 4. 측정 결과

원본 측정값은 `docs/ai-automation/metrics/baseline-v1.1.2/*.json`에 `plan.md` 6.5 형식으로 저장한다.

`상태`는 `measured`, `not_measured`, `invalidated` 중 하나다. `not_measured`이면 비고에 사유와 측정 예정 시점을 적는다(`plan.md` 7.2). 상태가 비어 있는 행은 처음 측정할 때 채운다. 나중에 측정한 값은 `not_measured` 행을 고치지 않고 새 행으로 추가한다.

| 지표 | 단위 | 상태 | 중앙값 | 평균 | 표준편차 | 반복 | 원본 파일 | 비고 |
|---|---|---|---|---|---|---|---|---|
| Clean build | s | measured | 14.03 | 14.25 | 1.10 | 워밍업 2 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-19-build-clean-001.json` | Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon |
| Incremental build (비 ABI) | s | measured | 2.11 | 2.18 | 0.38 | 워밍업 2 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-19-build-incremental-non_abi-001.json` | Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 측정 1→10회차 감소 추세(워밍업 2회로 데몬·JVM·캐시 워밍업 미완료 추정, 3.1): 2.94→1.85s. 표기 정정: 평균 2.19 → 2.18(JSON 2184.86ms 기준), 2026-12-29 |
| Incremental build (ABI) | s | measured | 2.72 | 2.84 | 0.35 | 워밍업 2 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-19-build-incremental-abi-001.json` | Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 측정 1→10회차 감소 추세(워밍업 2회로 데몬·JVM·캐시 워밍업 미완료 추정, 3.1): 3.71→2.76s. 표기 정정: 표준편차 0.36 → 0.35(JSON 354.7ms 기준), 2026-12-20 |
| No-op build | s | measured | 0.94 | 0.97 | 0.15 | 워밍업 2 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-19-build-noop-001.json` | Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 측정 1→10회차 감소 추세(워밍업 2회로 데몬·JVM·캐시 워밍업 미완료 추정, 3.1): 1.30→0.83s |
| APK 크기 | MB | measured | 5.415 | 5.415 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-20-app-size-apk-001.json` | 서명 전 `app-release-unsigned.apk`, 5,414,539 bytes(MB=10⁶ bytes). 3회 SHA-256 동일(결정적) |
| AAB 크기 | MB | measured | 6.495 | 6.495 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-20-app-size-aab-001.json` | 서명 전 `app-release.aab`, 6,495,318 bytes. 크기는 3회 동일하나 SHA-256은 매번 다름(비결정적, 원인 미확인) |
| Clean build (워밍업 10) | s | measured | 10.81 | 10.95 | 0.25 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-clean-001.json` | 워밍업 10회 측정 run1(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run1/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 실행 중(다른 앱 종료 여부). 이상 징후 확인: 앞5→뒤5 중앙값 −0.1%, 변동계수 2.3%(기준 이내). 비교 기준선 채택 전 → **2026-12-20 빌드 시간 비교 기준선으로 채택**(사용자 결정, 3.1). 채택 이유: 워밍업 10회 실행(run1·run2) 중 실행 안 변동계수가 가장 낮음(run1 2.3%, run2 11.1%). 측정 오차: run1과 run2의 중앙값 차이(14%)보다 작은 변화는 측정 오차로 봄 |
| Incremental build (비 ABI, 워밍업 10) | s | measured | 1.77 | 1.76 | 0.10 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-incremental-non_abi-001.json` | 워밍업 10회 측정 run1(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run1/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 실행 중(다른 앱 종료 여부). 이상 징후 확인: 앞5→뒤5 중앙값 −8.4%(기준 5% 초과), 변동계수 5.7%. 워밍업 10회 동안에도 감소가 이어짐(3.14→1.93s), 측정 1→10회차 1.89→1.66s. 비교 기준선 채택 전 → **2026-12-20 빌드 시간 비교 기준선으로 채택**(사용자 결정, 3.1). 채택 이유: 4개 시나리오를 한 실행 단위로 보아 실행 안 변동계수가 가장 낮은 run1을 채택. 이 시나리오만 보면 run2의 변동계수가 조금 낮음(run1 5.7%, run2 4.9%). 비 ABI는 수렴이 느림: 워밍업 10회 뒤에도 감소가 이어져 두 실행 모두 앞5→뒤5 기준(5%)을 넘음(run1 −8.4%, run2 −5.2%). 측정 오차: run1과 run2의 중앙값 차이(1%)보다 작은 변화는 측정 오차로 봄 |
| Incremental build (ABI, 워밍업 10) | s | measured | 2.38 | 2.38 | 0.07 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-incremental-abi-001.json` | 워밍업 10회 측정 run1(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run1/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 실행 중(다른 앱 종료 여부). 이상 징후 확인: 앞5→뒤5 중앙값 −3.5%, 변동계수 3.1%(기준 이내). 비교 기준선 채택 전 → **2026-12-20 빌드 시간 비교 기준선으로 채택**(사용자 결정, 3.1). 채택 이유: 워밍업 10회 실행(run1·run2) 중 실행 안 변동계수가 가장 낮음(run1 3.1%, run2 4.7%). 측정 오차: run1과 run2의 중앙값 차이(6%)보다 작은 변화는 측정 오차로 봄 |
| No-op build (워밍업 10) | s | measured | 0.81 | 0.80 | 0.05 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-noop-001.json` | 워밍업 10회 측정 run1(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run1/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 실행 중(다른 앱 종료 여부). 이상 징후 확인: 앞5→뒤5 중앙값 −5.2%(기준 5% 초과), 변동계수 5.7%. 측정값 0.74~0.88s 범위에서 오르내림. 비교 기준선 채택 전 → **2026-12-20 빌드 시간 비교 기준선으로 채택**(사용자 결정, 3.1). 채택 이유: 워밍업 10회 실행(run1·run2) 중 실행 안 변동계수가 가장 낮음(run1 5.7%, run2 17.7%). 측정 오차: run1과 run2의 중앙값 차이(7%)보다 작은 변화는 측정 오차로 봄 |
| Clean build (워밍업 10, run2) | s | measured | 12.31 | 12.34 | 1.37 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-clean-002.json` | 워밍업 10회 측정 run2(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run2/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 종료(측정 전 프로세스 없음 확인), 그 밖의 앱은 확인하지 않음. 이상 징후 확인: 앞5→뒤5 중앙값 −4.1%, 변동계수 11.1%(기준 10% 초과). 측정값 10.93~14.82s, 워밍업 4회차 21.96s 등 워밍업 구간도 불규칙. 비교 기준선 채택 전 |
| Incremental build (비 ABI, 워밍업 10, run2) | s | measured | 1.80 | 1.81 | 0.09 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-incremental-non_abi-002.json` | 워밍업 10회 측정 run2(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run2/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 종료(측정 전 프로세스 없음 확인), 그 밖의 앱은 확인하지 않음. 이상 징후 확인: 앞5→뒤5 중앙값 −5.2%(기준 5% 초과), 변동계수 4.9%. 비교 기준선 채택 전 |
| Incremental build (ABI, 워밍업 10, run2) | s | measured | 2.53 | 2.55 | 0.12 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-incremental-abi-002.json` | 워밍업 10회 측정 run2(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run2/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 종료(측정 전 프로세스 없음 확인), 그 밖의 앱은 확인하지 않음. 이상 징후 확인: 앞5→뒤5 중앙값 +4.6%, 변동계수 4.7%(기준 이내). 비교 기준선 채택 전 |
| No-op build (워밍업 10, run2) | s | measured | 0.87 | 0.92 | 0.16 | 워밍업 10 + 측정 10 | `metrics/baseline-v1.1.2/2026-12-20-build-noop-002.json` | 워밍업 10회 측정 run2(3.1, `scenario_id` …-v2, 원본 `raw-warmup10-run2/`). Mac14,2·JDK 21.0.10·Gradle 8.13, 빌드 캐시·configuration cache 미사용, warm daemon. 전원 연결, 측정 전후 발열·성능 경고 없음(`pmset`). Android Studio 종료(측정 전 프로세스 없음 확인), 그 밖의 앱은 확인하지 않음. 이상 징후 확인: 앞5→뒤5 중앙값 −17.8%(기준 5% 초과), 변동계수 17.7%(기준 10% 초과). 측정 5회차 1.32s(나머지 0.72~1.01s). 비교 기준선 채택 전 |
| Cold Start | ms | not_measured | | | | | | 6단계 Macrobenchmark 도입 때 기준 커밋 측정. 그 전 adb 측정은 선택(3절) |
| Hot Start | ms | not_measured | | | | | | 6단계 Macrobenchmark 도입 때 기준 커밋 측정. 그 전 adb 측정은 선택(3절). Hot·Warm은 실행 유형 간접 확인(3.3) |
| Warm Start | ms | not_measured | | | | | | 6단계 Macrobenchmark 도입 때 기준 커밋 측정. 그 전 adb 측정은 선택(3절). Hot·Warm은 실행 유형 간접 확인(3.3) |
| 메모리 (TOTAL PSS) | MB | not_measured | | | | | | 6단계 실기기 측정 도입 때 기준 커밋 측정. 그 전 adb 측정은 선택(3절) |
| Janky frames 비율 | % | not_measured | | | | | | 6단계 Macrobenchmark 도입 때 기준 커밋 측정. 그 전 adb 측정은 선택(3절) |
| 정적 분석 경고 수·복잡도 | 개 | not_measured | | | | | | 1단계 Detekt 도입 후 |
| 테스트 커버리지 | % | not_measured | | | | | | 1단계 Kover 도입 후 |
| 사진 로딩 시간 | ms | not_measured | | | | | | 6단계 Macrobenchmark 도입 후 |
| 수동 배포 소요 시간 | min | not_measured | | | | | | 다음 배포 때 기록(3.8) |
| 정적 분석 경고 수 | 개 | measured | 213 | 213 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-28-code-static_analysis-issues-001.json` | Detekt 1.23.8 기본 설정, 11개 모듈 합계(모듈별 값은 `raw-quality/quality-detekt.csv`). 기준 커밋에 도구 설정(`27f5453`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 복잡도(순환 복잡도 합계) | 개 | measured | 306 | 306 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-28-code-complexity-cyclomatic-001.json` | Detekt 1.23.8의 cyclomatic complexity(mcc), 11개 모듈 합계(모듈별 값은 `raw-quality/quality-detekt.csv`). 기준 커밋에 도구 설정(`27f5453`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 테스트 커버리지(라인) | % | measured | 0 | 0 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-28-test-coverage-line-001.json` | Kover 0.9.11, 11개 모듈 합계. 3,230줄 중 0줄(생성 코드 포함). 테스트는 자동 생성 예제뿐(3.6). 기준 커밋에 도구 설정(`27f5453`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 정적 분석 경고 수 (품질 기준 설정) | 개 | measured | 124 | 124 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-29-code-static_analysis-issues-001.json` | Detekt 1.23.8, `quality-standards.md` 8절 설정(`scenario_id` …-v2, 원본 `raw-quality-v2/`). 11개 모듈 합계, 기존 경고 목록 미적용. 기준 커밋에 도구 설정(`1198711`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 복잡도(순환 복잡도 합계) (품질 기준 설정) | 개 | measured | 306 | 306 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-29-code-complexity-cyclomatic-001.json` | Detekt 1.23.8의 cyclomatic complexity(mcc), 11개 모듈 합계. 기준 커밋에 도구 설정(`1198711`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 테스트 커버리지(라인) (품질 기준 설정) | % | measured | 0 | 0 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-29-test-coverage-line-001.json` | Kover 0.9.11, 11개 모듈 합계. 2,335줄 중 0줄(생성 코드와 미리보기 함수 제외). 테스트는 자동 생성 예제뿐(3.6). 기준 커밋에 도구 설정(`1198711`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 중복률 | % | measured | 12.06 | 12.06 | 0 | 3 | `metrics/baseline-v1.1.2/2026-12-29-code-duplication-lines-001.json` | PMD CPD 7.31.0, 100토큰 이상. 5,455줄 중 658줄, 5곳. 기준 커밋에 도구 설정(`1198711`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. 3회 같은 값 |
| 테스트 실행 시간 | ms | measured | 49 | 49.33 | 5.51 | 3 | `metrics/baseline-v1.1.2/2026-12-29-test-duration-001.json` | `testDebugUnitTest`와 `:core:model:test`의 테스트 9개(모두 통과) 실행 시간 합계, 컴파일 제외. 자동 생성 예제뿐(3.6). 기준 커밋에 도구 설정(`1198711`)만 적용(3.6). Mac14,2·macOS 27.3.1·JDK 21.0.10. |

## 5. 측정 기록 정정

측정 오류(잘못된 조건, 계산 오류, 잘못된 기기 등)가 확인되면 다음 순서로 정정한다.

1. 기존 측정 기록은 지우지 않고 `status`를 `invalidated`로 바꾸고, `invalidated_reason`에 이유와 확인 날짜를 적는다.
2. 다시 측정한 기록을 새 `measurement_id`로 추가하고, `supersedes`에 기존 `measurement_id`를 적는다.
3. 4절 표의 기존 행은 그대로 두고 "정정됨(새 `measurement_id`)"을 표시한 뒤, 정정한 값을 새 행으로 추가한다.
4. 정정 내용을 `plan.md` 7절 원칙에 따라 문서화 기록에 남긴다.

표기 오류는 위 절차 대신 다음처럼 정정한다. 원본 측정 기록(JSON)이 맞고, 4절 표에 옮겨 적은 값(반올림, 단위 환산, 옮겨 적기)만 틀린 경우다.

- 4절 표의 해당 값을 고치고, 같은 행 비고에 "표기 정정: 이전 값 → 새 값(근거), 날짜"를 남긴다.
- 원본 측정 기록(JSON)은 바꾸지 않는다.
