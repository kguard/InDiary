package com.kguard.indiary.core.data.repositoryimpl

import androidx.room.Room
import com.kguard.indiary.core.database.database.InDiaryDatabase
import com.kguard.indiary.core.database.database.InDiaryTypeConverters
import org.junit.rules.ExternalResource
import org.robolectric.RuntimeEnvironment

/** 테스트마다 빈 메모리 DB를 연다. */
class InMemoryDatabaseRule : ExternalResource() {
    lateinit var database: InDiaryDatabase
        private set

    override fun before() {
        database = Room.inMemoryDatabaseBuilder(RuntimeEnvironment.getApplication(), InDiaryDatabase::class.java)
            .addTypeConverter(InDiaryTypeConverters())
            .build()
    }

    override fun after() = database.close()
}
