package com.kguard.indiary.feature.memory.viewmodel

import com.kguard.indiary.core.domain.MemoryUseCase
import com.kguard.indiary.core.testing.FakeMemoryRepository
import com.kguard.indiary.core.testing.MainDispatcherRule
import com.kguard.indiary.core.testing.sampleMemory
import kotlinx.coroutines.test.runTest
import org.junit.Rule
import org.junit.Test
import kotlin.test.assertEquals

class MemoryMainViewModelTest {
    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private val memory1 = sampleMemory(1)
    private val memory2 = sampleMemory(2)
    private val repository = FakeMemoryRepository(memory1, memory2)
    private val viewModel by lazy { MemoryMainViewModel(MemoryUseCase(repository)) }

    @Test
    fun `추억 목록을 조회하면 저장된 추억이 목록에 나온다`() {
        viewModel.getMemories()

        assertEquals(listOf(memory1, memory2), viewModel.memory.value)
    }

    @Test
    fun `다시 조회하면 새로 저장된 추억이 목록에 나온다`() = runTest {
        val memory3 = sampleMemory(3)
        viewModel.getMemories()
        repository.insertMemory(memory3)

        viewModel.getMemories()

        assertEquals(listOf(memory1, memory2, memory3), viewModel.memory.value)
    }

    @Test
    fun `삭제하면 저장된 데이터와 목록에서 없어진다`() = runTest {
        viewModel.getMemories()

        viewModel.deleteMemory(memory1)

        assertEquals(listOf(memory2), repository.getMemories())
        assertEquals(listOf(memory2), viewModel.memory.value)
    }
}
