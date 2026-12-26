import org.gradle.api.Plugin
import org.gradle.api.Project

/**
 * 품질 검사 도구(ADR-0003)를 모듈에 적용한다.
 * - Detekt: 기본 설정으로 적용한다(설정 파일·기준선 없음).
 * - Kover: 루트 프로젝트에서 커버리지를 합친다. 검증 규칙은 두지 않는다.
 *
 * 플러그인 클래스는 루트 build.gradle.kts의 plugins 블록(apply false)에서 classpath에 올린다.
 */
class QualityConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target.pluginManager) {
            apply("io.gitlab.arturbosch.detekt")
            apply("org.jetbrains.kotlinx.kover")
        }
    }
}
