package com.kguard.indiary.core.database.database

import android.database.sqlite.SQLiteDatabase
import com.kguard.indiary.core.database.di.DatabaseModule
import com.kguard.indiary.core.database.entity.Memory
import com.kguard.indiary.core.database.entity.Person
import kotlinx.coroutines.test.runTest
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import java.io.File
import kotlin.test.assertEquals

/**
 * 이전 버전의 DB 파일을 스키마 JSON으로 만들고, 앱이 쓰는 [DatabaseModule]로 열어 기록이 남는지 확인한다.
 * 스키마 버전을 추가하면 [savedRows]에 그 버전의 가상 데이터를 추가한다.
 */
@RunWith(RobolectricTestRunner::class)
class InDiaryDatabaseUpdateTest {
    private val application = RuntimeEnvironment.getApplication()
    private val schemaDirectory = File("schemas", InDiaryDatabase::class.java.name)

    @Test
    fun `모든 스키마 버전에 가상 데이터가 있다`() {
        val schemaVersions = schemaDirectory.listFiles().orEmpty().map { it.nameWithoutExtension.toInt() }.toSet()

        assertEquals(schemaVersions, savedRows.keys)
    }

    @Test
    fun `저장된 버전이 무엇이든 앱에서 열면 사람과 추억의 기록이 그대로 남는다`() = runTest {
        savedRows.forEach { (version, rows) ->
            createDatabase(version, rows)

            val database = DatabaseModule.provideInDiaryDatabase(application)

            assertEquals(persons, database.personDao.getPersons(), "버전 ${version}의 사람")
            assertEquals(memories, database.memoryDao.getMemories(), "버전 ${version}의 추억")
            database.close()
        }
    }

    private fun createDatabase(version: Int, rows: List<String>) {
        val schema = JSONObject(File(schemaDirectory, "$version.json").readText()).getJSONObject("database")
        application.deleteDatabase(DATABASE_NAME)
        val file = application.getDatabasePath(DATABASE_NAME).apply { parentFile?.mkdirs() }
        SQLiteDatabase.openOrCreateDatabase(file, null).use { database ->
            schema.getJSONArray("entities").objects().forEach { entity ->
                val tableName = entity.getString("tableName")
                val indices = entity.optJSONArray("indices")?.objects().orEmpty()
                (listOf(entity) + indices).forEach {
                    database.execSQL(it.getString("createSql").replace("\${TABLE_NAME}", tableName))
                }
            }
            val setupQueries = schema.getJSONArray("setupQueries")
            repeat(setupQueries.length()) { database.execSQL(setupQueries.getString(it)) }
            rows.forEach(database::execSQL)
            database.version = version
        }
    }

    private fun JSONArray.objects() = List(length()) { getJSONObject(it) }

    private companion object {
        const val DATABASE_NAME = "InDiary DB"

        val persons = listOf(
            Person(1, "사람1", "19910101", 0, "사람 메모1", "2024-01-01", true),
            Person(2, "사람2", null, 1, null, "2024-01-02", false),
        )
        val memories = listOf(
            Memory(1, "제목1", "2025-02-01", "내용1", listOf("사진1", "사진2"), 1),
            Memory(2, "제목2", "2025-02-02", null, listOf(null, "사진3"), null),
        )

        /** 스키마 버전마다 DB에 넣어 둘 [persons]와 [memories]. */
        val savedRows = mapOf(
            6 to listOf(
                "INSERT INTO Person (personId, PersonName, PersonBirth, PersonGender, PersonMemo, PersonMake, " +
                    "PersonFavorite) VALUES (1, '사람1', '19910101', 0, '사람 메모1', '2024-01-01', 1), " +
                    "(2, '사람2', NULL, 1, NULL, '2024-01-02', 0)",
                "INSERT INTO Memory (memoryId, MemoryTitle, MemoryDate, MemoryContent, MemoryImageList, personId) " +
                    "VALUES (1, '제목1', '2025-02-01', '내용1', '[\"사진1\",\"사진2\"]', 1), " +
                    "(2, '제목2', '2025-02-02', NULL, '[null,\"사진3\"]', NULL)",
            ),
        )
    }
}
