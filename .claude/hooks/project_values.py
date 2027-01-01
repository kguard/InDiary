"""이 프로젝트의 값. 다른 프로젝트에 옮길 때 이 파일만 새로 쓴다(프레임워크가 다르면 규칙 파일도 새로 쓴다)."""

RULES = ["android_rules"]  # 쓸 규칙 파일

# ── 공통 검사 ──
CHECK_SETTINGS = [  # 검사 기준을 정하는 파일. project.md 2절의 "품질 검사 설정", CI 워크플로와 이 Hook
    "config/detekt/*",
    "build.gradle.kts",
    "build-logic/convention/src/main/kotlin/QualityConventionPlugin.kt",
    "build-logic/convention/src/main/kotlin/AndroidApplicationConventionPlugin.kt",
    "build-logic/convention/src/main/kotlin/AndroidLibraryConventionPlugin.kt",
    "build-logic/convention/src/main/kotlin/JvmLibraryConventionPlugin.kt",
    "build-logic/convention/src/main/kotlin/AndroidRobolectricConventionPlugin.kt",
    ".github/*",
    "*lint.xml",
    "*lint-baseline.xml",
    ".claude/settings.json",
    ".claude/hooks/*",
]
SECRET_FILES = ["*.jks", "*.keystore", "*.p12", "local.properties", "google-services.json", "*service-account*.json"]

# ── 안드로이드 규칙 ──
UI_MODULES = ("app/", "feature/", "core/ui/", "core/designsystem/")
THEME_DIR = "/designsystem/theme/"
PREVIEW_ANNOTATIONS = ("Preview", "ThemePreviews")
PREVIEW_NAME = r"Prev$"
RESOURCE_DIRS = ("app/src/main/res", "core/*/src/main/res", "feature/*/src/main/res")
STRING_NAME = r"[A-Z][A-Za-z0-9]*|app_name"
DRAWABLE_NAME = r"(?:ic|bg)_[a-z0-9_]+"
DATABASE_DIR = "core/database/"
DATABASE_RISK = "`fallbackToDestructiveMigration`이 설정되어 있어 마이그레이션이 없으면 사용자의 기록이 삭제된다"
BUILD_VERSIONS = [  # 의존성 작업에서 함께 바꾸지 않는 버전
    ("gradle/libs.versions.toml", r"^\s*(?:androidGradlePlugin|kotlin|ksp)\s*="),
    ("gradle/wrapper/gradle-wrapper.properties", r"^\s*distributionUrl\s*="),
    ("*.kt*", r"\b(?:minSdk|compileSdk|targetSdk)\s*="),
]
# 정적 분석은 GitHub Actions에서 실행하므로 Detekt 명령(DETEKT, DETEKT_TIMEOUT_SECONDS, JDK_VERSION)을 적지 않는다(ADR-0005)

# 이 프로젝트의 규칙이 적힌 곳. 1부와 2부의 절 번호는 어느 프로젝트에서나 같아 규칙 파일에 적혀 있다.
RESOURCE_RULE = "development-rules.md 11절"
NAME_RULE = "development-rules.md 12절"
DATABASE_RULE = "development-rules.md 14절"
