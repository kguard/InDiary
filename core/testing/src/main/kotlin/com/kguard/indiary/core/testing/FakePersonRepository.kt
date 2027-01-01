package com.kguard.indiary.core.testing

import com.kguard.indiary.core.data.repository.MemoryRepository
import com.kguard.indiary.core.data.repository.PersonRepository
import com.kguard.indiary.core.model.DomainPerson

/**
 * 메모리에 저장하는 [PersonRepository]. 없는 번호를 조회하면 실제 구현처럼 예외를 던진다.
 * [memoryRepository]를 넣으면 추억이 남아 있는 사람을 삭제할 때도 예외를 던진다.
 */
class FakePersonRepository(
    vararg persons: DomainPerson,
    private val memoryRepository: MemoryRepository? = null,
) : PersonRepository {
    private val persons = persons.map { it.copy() }.toMutableList()

    override suspend fun getPersons(): List<DomainPerson> = persons.map { it.copy() }

    override suspend fun getPersonsName(): List<String> = persons.map { it.name }

    override suspend fun getPerson(personId: Int): DomainPerson =
        checkNotNull(persons.find { it.personId == personId }) { "사람 ${personId}번이 없다" }.copy()

    override suspend fun getPersonId(name: String): Int = persons.first { it.name == name }.personId

    override suspend fun updatePerson(person: DomainPerson) {
        persons.replaceAll { if (it.personId == person.personId) person.copy() else it }
    }

    override suspend fun insertPerson(person: DomainPerson) {
        check(persons.none { it.personId == person.personId }) { "사람 ${person.personId}번이 이미 있다" }
        persons += if (person.personId == 0) person.copy(personId = nextId()) else person.copy()
    }

    override suspend fun deletePerson(person: DomainPerson) {
        check(memoryRepository?.getPersonMemories(person.personId).isNullOrEmpty()) { "추억이 남아 있다" }
        persons.removeAll { it.personId == person.personId }
    }

    private fun nextId() = (persons.maxOfOrNull { it.personId } ?: 0) + 1
}
