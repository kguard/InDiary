package com.kguard.indiary.core.domain

import com.kguard.indiary.core.model.DomainPerson
import com.kguard.indiary.core.model.InvalidPersonException
import com.kguard.indiary.core.testing.FakePersonRepository
import com.kguard.indiary.core.testing.samplePerson
import kotlinx.coroutines.test.runTest
import org.junit.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith

class PersonUseCaseTest {
    private val person1 = samplePerson(1)
    private val person2 = samplePerson(2)

    @Test
    fun `사람 목록은 즐겨찾기가 먼저 나오고 그 안에서 이름순이다`() = runTest {
        val useCase = PersonUseCase(
            FakePersonRepository(
                samplePerson(1, name = "나"),
                samplePerson(2, name = "가"),
                samplePerson(3, name = "라", favorite = true),
                samplePerson(4, name = "다", favorite = true),
            )
        )

        assertEquals(listOf("다", "라", "가", "나"), useCase.getPersons().map { it.name })
    }

    @Test
    fun `저장된 사람이 없으면 빈 목록을 준다`() = runTest {
        assertEquals(emptyList(), PersonUseCase(FakePersonRepository()).getPersons())
    }

    @Test
    fun `이름이 비었거나 공백뿐이면 추가하지 않고 예외를 던진다`() = runTest {
        val useCase = PersonUseCase(FakePersonRepository())

        assertFailsWith<InvalidPersonException> { useCase.insertPerson(samplePerson(1, name = "")) }
        assertFailsWith<InvalidPersonException> { useCase.insertPerson(samplePerson(1, name = "  ")) }

        assertEquals(emptyList<DomainPerson>(), useCase.getPersons())
    }

    @Test
    fun `추가한 사람이 저장된다`() = runTest {
        val useCase = PersonUseCase(FakePersonRepository(person1))

        useCase.insertPerson(person2)

        assertEquals(listOf(person1, person2), useCase.getPersons())
    }

    @Test
    fun `번호로 그 사람을 조회한다`() = runTest {
        assertEquals(person2, PersonUseCase(FakePersonRepository(person1, person2)).getPerson(2))
    }

    @Test
    fun `수정한 내용이 저장된다`() = runTest {
        val useCase = PersonUseCase(FakePersonRepository(person1, person2))
        val updated = samplePerson(2, name = "바뀐 이름")

        useCase.updatePerson(updated)

        assertEquals(person1, useCase.getPerson(1))
        assertEquals(updated, useCase.getPerson(2))
    }

    @Test
    fun `삭제한 사람만 없어진다`() = runTest {
        val useCase = PersonUseCase(FakePersonRepository(person1, person2))

        useCase.deletePerson(person1)

        assertEquals(listOf(person2), useCase.getPersons())
    }
}
