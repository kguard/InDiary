import io.gitlab.arturbosch.detekt.extensions.DetektExtension
import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.kotlin.dsl.configure

/**
 * 품질 검사 도구(ADR-0003)를 모듈에 적용한다. 기준은 docs/ai-automation/quality-standards.md를 따른다.
 * - Detekt: 기본 설정에 config/detekt/detekt.yml을 더하고, 모듈별 기존 경고 목록에 없는 경고만 실패로 본다.
 * - Kover: 루트 프로젝트에서 커버리지를 합친다. 제외 대상은 루트 build.gradle.kts에 있다.
 *
 * 플러그인 클래스는 루트 build.gradle.kts의 plugins 블록(apply false)에서 classpath에 올린다.
 */
class QualityConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target.pluginManager) {
            apply("io.gitlab.arturbosch.detekt")
            apply("org.jetbrains.kotlinx.kover")
        }

        // 예: :feature:memory -> feature-memory.xml
        val baselineName = target.path.removePrefix(":").replace(':', '-')
        target.extensions.configure<DetektExtension> {
            buildUponDefaultConfig = true
            config.setFrom(target.rootProject.file("config/detekt/detekt.yml"))
            baseline = target.rootProject.file("config/detekt/baseline/$baselineName.xml")
        }
    }
}
