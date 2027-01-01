package com.kguard.indiary.core.data.repositoryimpl

import com.kguard.indiary.core.model.DomainMemory
import com.kguard.indiary.core.testing.sampleMemory
import com.kguard.indiary.core.testing.samplePerson
import kotlinx.coroutines.test.runTest
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import kotlin.test.assertEquals

@RunWith(RobolectricTestRunner::class)
class MemoryRepositoryImplTest {
    @get:Rule
    val databaseRule = InMemoryDatabaseRule()

    private val repository by lazy { MemoryRepositoryImpl(databaseRule.database.memoryDao) }
    private val memory1 = sampleMemory(1, personId = 1).copy(imageList = listOf("사진1", "사진2"))
    private val memory2 = sampleMemory(2, personId = 2)
    private val memory3 = sampleMemory(3).copy(content = null)

    @Test
    fun `저장한 추억의 모든 항목을 그대로 읽는다`() = runTest {
        save(memory1, memory2, memory3)

        assertEquals(listOf(memory1, memory2, memory3), repository.getMemories())
        assertEquals(memory1, repository.getMemory(1))
        assertEquals(memory3, repository.getMemory(3))
    }

    @Test
    fun `사진 목록은 빈 목록과 여러 장과 null이 섞인 목록을 그대로 읽는다`() = runTest {
        val imageLists = listOf(emptyList(), listOf("사진1", "사진2"), listOf(null, "사진3"))
        val memories = imageLists.mapIndexed { index, images -> sampleMemory(index + 1).copy(imageList = images) }
        save(*memories.toTypedArray())

        assertEquals(imageLists, repository.getMemories().map { it.imageList })
    }

    @Test
    fun `사람별 조회는 그 사람의 추억만 준다`() = runTest {
        save(memory1, memory2, memory3)

        assertEquals(listOf(memory2), repository.getPersonMemories(2))
    }

    @Test
    fun `수정하면 모든 항목이 바뀌고 다른 추억은 그대로다`() = runTest {
        save(memory1, memory2, memory3)
        val updated = sampleMemory(4, personId = 2).copy(memoryId = 1, imageList = listOf("사진4"))

        repository.updateMemory(updated)

        assertEquals(listOf(updated, memory2, memory3), repository.getMemories())
    }

    @Test
    fun `삭제하면 그 추억만 없어진다`() = runTest {
        save(memory1, memory2, memory3)

        repository.deleteMemory(memory2)

        assertEquals(listOf(memory1, memory3), repository.getMemories())
    }

    private suspend fun save(vararg memories: DomainMemory) {
        val personRepository = PersonRepositoryImpl(databaseRule.database.personDao)
        listOf(samplePerson(1), samplePerson(2)).forEach { personRepository.insertPerson(it) }
        memories.forEach { repository.insertMemory(it) }
    }
}
