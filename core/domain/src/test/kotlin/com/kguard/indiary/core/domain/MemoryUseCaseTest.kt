package com.kguard.indiary.core.domain

import com.kguard.indiary.core.testing.FakeMemoryRepository
import com.kguard.indiary.core.testing.sampleMemory
import kotlinx.coroutines.test.runTest
import org.junit.Test
import kotlin.test.assertEquals

class MemoryUseCaseTest {
    private val memory1 = sampleMemory(1, personId = 1)
    private val memory2 = sampleMemory(2, personId = 2)
    private val memory3 = sampleMemory(3)
    private val useCase = MemoryUseCase(FakeMemoryRepository(memory1, memory2, memory3))

    @Test
    fun `저장된 추억을 모두 조회한다`() = runTest {
        assertEquals(listOf(memory1, memory2, memory3), useCase.getMemories())
    }

    @Test
    fun `사람 번호로 그 사람의 추억만 조회한다`() = runTest {
        assertEquals(listOf(memory2), useCase.getPersonMemories(2))
    }

    @Test
    fun `번호로 그 추억을 조회한다`() = runTest {
        assertEquals(memory2, useCase.getMemory(2))
    }

    @Test
    fun `추가한 추억이 저장된다`() = runTest {
        val memory4 = sampleMemory(4)

        useCase.insertMemory(memory4)

        assertEquals(listOf(memory1, memory2, memory3, memory4), useCase.getMemories())
    }

    @Test
    fun `수정한 내용이 저장된다`() = runTest {
        val updated = memory2.copy(title = "바뀐 제목")

        useCase.updateMemory(updated)

        assertEquals(listOf(memory1, updated, memory3), useCase.getMemories())
    }

    @Test
    fun `삭제한 추억만 없어진다`() = runTest {
        useCase.deleteMemory(memory2)

        assertEquals(listOf(memory1, memory3), useCase.getMemories())
    }
}
