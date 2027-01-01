import com.android.build.gradle.LibraryExtension
import com.kguard.indiary.libs
import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.api.tasks.testing.Test
import org.gradle.kotlin.dsl.configure
import org.gradle.kotlin.dsl.dependencies
import org.gradle.kotlin.dsl.withType

/**
 * Robolectric으로 화면과 DB를 테스트하는 모듈에 적용한다(ADR-0005).
 * - 안드로이드 리소스 포함과 `--add-opens`는 Robolectric 공식 문서의 설정이다.
 * - 화면 테스트에 필요한 `ui-test-manifest`는 debug에만 있다. 그래서 Compose를 쓰는 모듈의 release 단위 테스트는 실행하지 않는다.
 */
class AndroidRobolectricConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            pluginManager.apply("com.android.library")
            extensions.configure<LibraryExtension> {
                testOptions.unitTests.isIncludeAndroidResources = true
            }
            tasks.withType<Test>().configureEach {
                maxHeapSize = "2g"
                jvmArgs(OPENED_PACKAGES.map { "--add-opens=$it=ALL-UNNAMED" })
            }
            pluginManager.withPlugin("kguard.android.library.compose") {
                tasks.withType<Test>().configureEach { enabled = !name.contains("Release") }
            }
            dependencies {
                add("testImplementation", libs.findLibrary("junit4").get())
                add("testImplementation", libs.findLibrary("robolectric").get())
                add("testImplementation", libs.findLibrary("kotlinx.coroutines.test").get())
            }
        }
    }

    private companion object {
        val OPENED_PACKAGES = listOf(
            "java.base/java.lang",
            "java.base/java.util",
            "java.base/java.io",
            "java.base/java.net",
            "java.base/java.security",
            "java.base/java.text",
            "java.base/jdk.internal.access",
            "java.desktop/java.awt.font",
            "jdk.compiler/com.sun.tools.javac.api",
        )
    }
}
