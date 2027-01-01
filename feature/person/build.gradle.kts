plugins {
    alias(libs.plugins.kguard.android.feature)
    alias(libs.plugins.kguard.android.library.compose)
    alias(libs.plugins.kguard.android.robolectric)
}

android {
    namespace = "com.kguard.indiary.feature.person"
}
dependencies {

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.appcompat)
    implementation(libs.android.material)
    implementation(libs.androidx.activity.compose)
    implementation(projects.feature.memory)

    testImplementation(libs.androidx.compose.ui.test.junit4)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}
