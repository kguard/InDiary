plugins {
    alias(libs.plugins.kguard.android.library)
}

android {
    namespace = "com.kguard.indiary.core.testing"
}

dependencies {
    api(projects.core.data)
    api(projects.core.model)
    api(libs.junit4)
    api(libs.kotlinx.coroutines.test)
}
