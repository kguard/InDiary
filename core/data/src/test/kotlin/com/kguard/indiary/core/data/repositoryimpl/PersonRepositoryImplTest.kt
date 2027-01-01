package com.kguard.indiary.core.data.repositoryimpl

import android.database.sqlite.SQLiteConstraintException
import com.kguard.indiary.core.model.DomainPerson
import com.kguard.indiary.core.testing.sampleMemory
import com.kguard.indiary.core.testing.samplePerson
import kotlinx.coroutines.test.runTest
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith

@RunWith(RobolectricTestRunner::class)
class PersonRepositoryImplTest {
    @get:Rule
    val databaseRule = InMemoryDatabaseRule()

    private val repository by lazy { PersonRepositoryImpl(databaseRule.database.personDao) }
    private val person1 = samplePerson(1, favorite = true)
    private val person2 = samplePerson(2).copy(birth = null, memo = null)

    @Test
    fun `저장한 사람의 모든 항목을 그대로 읽는다`() = runTest {
        save(person1, person2)

        assertEquals(listOf(person1, person2), repository.getPersons())
        assertEquals(person1, repository.getPerson(1))
        assertEquals(person2, repository.getPerson(2))
    }

    @Test
    fun `수정하면 모든 항목이 바뀌고 다른 사람은 그대로다`() = runTest {
        save(person1, person2)
        val updated = samplePerson(3, favorite = false).copy(personId = 1, gender = 2)

        repository.updatePerson(updated)

        assertEquals(listOf(updated, person2), repository.getPersons())
    }

    @Test
    fun `삭제하면 그 사람만 없어진다`() = runTest {
        save(person1, person2)

        repository.deletePerson(person1)

        assertEquals(listOf(person2), repository.getPersons())
    }

    @Test
    fun `추억이 남아 있는 사람을 삭제하면 예외가 나고 사람과 추억이 모두 남는다`() = runTest {
        val memoryRepository = MemoryRepositoryImpl(databaseRule.database.memoryDao)
        val memory = sampleMemory(1, personId = 1)
        save(person1)
        memoryRepository.insertMemory(memory)

        assertFailsWith<SQLiteConstraintException> { repository.deletePerson(person1) }

        assertEquals(listOf(person1), repository.getPersons())
        assertEquals(listOf(memory), memoryRepository.getMemories())
    }

    private suspend fun save(vararg persons: DomainPerson) = persons.forEach { repository.insertPerson(it) }
}
