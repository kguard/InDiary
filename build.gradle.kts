buildscript {
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        classpath(libs.google.oss.licenses.plugin)
//        {
//            exclude(group = "com.google.protobuf")
//        }
    }
}
// Top-level build file where you can add configuration options common to all sub-projects/modules.
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.navigation.safeargs) apply false
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.ksp) apply false
    alias(libs.plugins.room) apply false
    alias(libs.plugins.compose) apply false
    alias(libs.plugins.hilt) apply false
    alias(libs.plugins.detekt) apply false
    alias(libs.plugins.kover)
}

// 루트에서 대상 모듈의 Kover 커버리지를 합친다(ADR-0003).
dependencies {
    kover(project(":app"))
    kover(project(":core:common"))
    kover(project(":core:data"))
    kover(project(":core:database"))
    kover(project(":core:designsystem"))
    kover(project(":core:domain"))
    kover(project(":core:model"))
    kover(project(":core:network"))
    kover(project(":core:ui"))
    kover(project(":feature:memory"))
    kover(project(":feature:person"))
}

// 생성 코드와 미리보기를 커버리지에서 제외한다(docs/ai-automation/quality-standards.md 9절).
kover {
    reports {
        filters {
            excludes {
                classes(
                    // Hilt
                    "*.Hilt_*",
                    "*_HiltModules*",
                    "*_HiltComponents*",
                    "*_Factory",
                    "*_Factory\$*",
                    "*_Provide*Factory",
                    "*_Provide*Factory\$*",
                    "*_MembersInjector",
                    "*_GeneratedInjector",
                    "*.Dagger*",
                    "hilt_aggregated_deps.*",
                    "dagger.hilt.internal.*",
                    // Room
                    "*_Impl",
                    "*_Impl\$*",
                    // 데이터 바인딩
                    "*.BR",
                    "*.DataBinderMapperImpl",
                    "*.DataBinderMapperImpl\$*",
                    "*.databinding.*",
                    // 빌드
                    "*.BuildConfig",
                )
                annotatedBy(
                    "androidx.compose.ui.tooling.preview.Preview",
                    "*.ThemePreviews",
                )
            }
        }
        // 줄 커버리지 하한값(docs/ai-automation/quality-standards.md 13절)
        verify {
            rule {
                minBound(28)
            }
        }
    }
}

// feature 모듈이 다른 feature 모듈에 의존하면 실패한다(ADR-0001).
// 모든 의존성 설정에 선언된 프로젝트 의존을 검사한다. projects.feature.x와 project(":feature:x") 모두 ProjectDependency다.
// check에는 연결하지 않는다(규칙 고정은 1단계 7번 작업).
tasks.register("checkFeatureDependencies") {
    group = "verification"
    description = "feature 모듈 사이의 직접 의존을 검사한다(ADR-0001)."
    doLast {
        val featurePrefix = ":feature:"
        val violations = subprojects
            .filter { it.path.startsWith(featurePrefix) }
            .flatMap { featureProject ->
                featureProject.configurations.flatMap { configuration ->
                    configuration.dependencies
                        .withType(ProjectDependency::class.java)
                        .filter { it.path.startsWith(featurePrefix) && it.path != featureProject.path }
                        .map { "${featureProject.path} -> ${it.path} (${configuration.name})" }
                }
            }
            .distinct()
            .sorted()
        if (violations.isNotEmpty()) {
            throw GradleException(
                "feature 모듈 사이의 직접 의존이 있습니다(ADR-0001):\n" +
                    violations.joinToString("\n") { "  $it" }
            )
        }
        logger.lifecycle("feature 모듈 사이의 직접 의존이 없습니다.")
    }
}

