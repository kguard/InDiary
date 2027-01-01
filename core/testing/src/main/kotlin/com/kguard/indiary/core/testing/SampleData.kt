package com.kguard.indiary.core.testing

import com.kguard.indiary.core.model.DomainMemory
import com.kguard.indiary.core.model.DomainPerson

/** 항목마다 값이 다른 가상의 사람. [personId]는 1부터 9까지 쓴다. */
fun samplePerson(personId: Int, name: String = "사람$personId", favorite: Boolean = false) = DomainPerson(
    personId = personId,
    name = name,
    birth = "1991010$personId",
    gender = personId % 2,
    memo = "사람 메모$personId",
    make = "2024-01-0$personId",
    favorite = favorite,
)

/** 항목마다 값이 다른 가상의 추억. [memoryId]는 1부터 9까지 쓴다. */
fun sampleMemory(memoryId: Int, personId: Int? = null) = DomainMemory(
    memoryId = memoryId,
    title = "제목$memoryId",
    date = "2025-02-0$memoryId",
    content = "내용$memoryId",
    imageList = emptyList(),
    personId = personId,
)
