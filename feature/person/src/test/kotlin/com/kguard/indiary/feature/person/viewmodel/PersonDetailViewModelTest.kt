package com.kguard.indiary.feature.person.viewmodel

import androidx.lifecycle.SavedStateHandle
import com.kguard.indiary.core.domain.MemoryUseCase
import com.kguard.indiary.core.domain.PersonUseCase
import com.kguard.indiary.core.model.DomainMemory
import com.kguard.indiary.core.model.DomainPerson
import com.kguard.indiary.core.testing.FakeMemoryRepository
import com.kguard.indiary.core.testing.FakePersonRepository
import com.kguard.indiary.core.testing.MainDispatcherRule
import com.kguard.indiary.core.testing.sampleMemory
import com.kguard.indiary.core.testing.samplePerson
import kotlinx.coroutines.test.runTest
import org.junit.Rule
import org.junit.Test
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import kotlin.test.assertEquals

class PersonDetailViewModelTest {
    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private val person1 = samplePerson(1)
    private val person2 = samplePerson(2)
    private val memory1 = sampleMemory(1, personId = 1)
    private val memory2 = sampleMemory(2, personId = 2)
    private val memory3 = sampleMemory(3, personId = 2)
    private val memoryRepository = FakeMemoryRepository(memory1, memory2, memory3)
    private val personRepository = FakePersonRepository(person1, person2)

    @Test
    fun `전달받은 번호의 사람과 그 사람의 추억만 불러온다`() {
        val viewModel = createViewModel(personId = 2)

        assertEquals(person2, viewModel.person.value)
        assertEquals(listOf(memory2, memory3), viewModel.memories.value)
    }

    @Test
    fun `번호가 없으면 아무것도 불러오지 않는다`() {
        val viewModel = createViewModel(personId = null)

        assertEquals(DomainPerson(), viewModel.person.value)
        assertEquals(emptyList<DomainMemory>(), viewModel.memories.value)
    }

    @Test
    fun `추억을 삭제하면 그 사람의 추억 목록에서 없어진다`() = runTest {
        val viewModel = createViewModel(personId = 2)

        viewModel.deleteMemory(memory2)

        assertEquals(listOf(memory1, memory3), memoryRepository.getMemories())
        assertEquals(listOf(memory3), viewModel.memories.value)
    }

    @Test
    fun `사람을 수정하면 화면에 보일 사람 정보가 바뀐다`() {
        val viewModel = createViewModel(personId = 2)
        val updated = samplePerson(2, name = "바뀐 이름")

        viewModel.updatePerson(updated)

        assertEquals(updated, viewModel.person.value)
    }

    @Test
    fun `사람을 삭제하면 저장된 데이터에서 없어진다`() = runTest {
        val viewModel = createViewModel(personId = 2)

        viewModel.deletePerson(person2)

        assertEquals(listOf(person1), personRepository.getPersons())
    }

    @Test
    fun `나이는 생일 전날까지 한 살 적고 생일부터 한 살 늘어난다`() {
        val viewModel = createViewModel(personId = null)
        val today = LocalDate.now()

        assertEquals("19", viewModel.getAge(birth(today.plusDays(1).minusYears(20))))
        assertEquals("20", viewModel.getAge(birth(today.minusYears(20))))
    }

    @Test
    fun `생년월일이 없거나 여덟 자리 날짜 형식이 아니면 나이는 물음표다`() {
        val viewModel = createViewModel(personId = null)

        listOf("null", "", "1991-01-01", "9101011", "199101011").forEach {
            assertEquals("?", viewModel.getAge(it), "생년월일 `$it`")
        }
    }

    private fun birth(date: LocalDate) = date.format(DateTimeFormatter.BASIC_ISO_DATE)

    private fun createViewModel(personId: Int?) = PersonDetailViewModel(
        personUseCase = PersonUseCase(personRepository),
        memoryUseCase = MemoryUseCase(memoryRepository),
        savedStateHandle = SavedStateHandle(if (personId == null) emptyMap() else mapOf("personId" to personId)),
    )
}
