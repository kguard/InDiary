package com.kguard.indiary.core.testing

import com.kguard.indiary.core.data.repository.MemoryRepository
import com.kguard.indiary.core.model.DomainMemory

/** 메모리에 저장하는 [MemoryRepository]. 없는 번호를 조회하면 실제 구현처럼 예외를 던진다. */
class FakeMemoryRepository(vararg memories: DomainMemory) : MemoryRepository {
    private val memories = memories.map { it.copy() }.toMutableList()

    override suspend fun getMemories(): List<DomainMemory> = memories.map { it.copy() }

    override suspend fun getMemory(memoryId: Int): DomainMemory =
        checkNotNull(memories.find { it.memoryId == memoryId }) { "추억 ${memoryId}번이 없다" }.copy()

    override suspend fun getPersonMemories(personId: Int): List<DomainMemory> =
        memories.filter { it.personId == personId }.map { it.copy() }

    override suspend fun updateMemory(memory: DomainMemory) {
        memories.replaceAll { if (it.memoryId == memory.memoryId) memory.copy() else it }
    }

    override suspend fun insertMemory(memory: DomainMemory) {
        check(memories.none { it.memoryId == memory.memoryId }) { "추억 ${memory.memoryId}번이 이미 있다" }
        memories += if (memory.memoryId == 0) memory.copy(memoryId = nextId()) else memory.copy()
    }

    override suspend fun deleteMemory(memory: DomainMemory) {
        memories.removeAll { it.memoryId == memory.memoryId }
    }

    private fun nextId() = (memories.maxOfOrNull { it.memoryId } ?: 0) + 1
}
