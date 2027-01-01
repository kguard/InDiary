package com.kguard.indiary.feature.memory.screen

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertLeftPositionInRootIsEqualTo
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipe
import androidx.compose.ui.test.swipeLeft
import androidx.compose.ui.test.swipeRight
import com.kguard.indiary.core.designsystem.R
import com.kguard.indiary.core.designsystem.theme.IndiaryTheme
import com.kguard.indiary.core.domain.MemoryUseCase
import com.kguard.indiary.core.model.DomainMemory
import com.kguard.indiary.core.testing.FakeMemoryRepository
import com.kguard.indiary.core.testing.sampleMemory
import com.kguard.indiary.feature.memory.viewmodel.MemoryMainViewModel
import kotlinx.coroutines.runBlocking
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import kotlin.test.assertEquals

@RunWith(RobolectricTestRunner::class)
class MemoryMainScreenTest {
    @get:Rule
    val composeRule = createComposeRule()

    private val memory1 = sampleMemory(1)
    private val memory2 = sampleMemory(2)
    private val memory3 = sampleMemory(3)
    private val clickedIds = mutableListOf<Int>()
    private val deletedMemories = mutableListOf<DomainMemory>()

    @Test
    fun `추억마다 제목과 날짜가 보인다`() {
        showScreen(memory1, memory2, memory3)

        listOf(memory1, memory2, memory3).forEach {
            composeRule.onNode(hasText(it.title) and hasText(it.date)).assertIsDisplayed()
        }
    }

    @Test
    fun `추억이 없으면 카드가 없다`() {
        showScreen()

        composeRule.onAllNodes(hasClickAction()).assertCountEquals(0)
    }

    @Test
    fun `사진이 없으면 사진 추가 안내 문구가 보인다`() {
        showScreen(memory1)

        composeRule.onNodeWithText(NO_PHOTO).assertIsDisplayed()
    }

    @Test
    fun `사진이 있으면 사진 추가 안내 문구가 보이지 않는다`() {
        showScreen(memory1.copy(imageList = listOf("사진1")))

        composeRule.onNodeWithText(memory1.title).assertIsDisplayed()
        composeRule.onNodeWithText(NO_PHOTO).assertDoesNotExist()
    }

    @Test
    fun `카드를 누르면 그 추억의 번호가 전달된다`() {
        showScreen(memory1, memory2, memory3)

        card(memory2).performClick()

        assertEquals(listOf(2), clickedIds)
    }

    @Test
    fun `카드를 왼쪽으로 밀면 그 추억의 삭제 확인창이 뜨고 아직 삭제를 요청하지 않는다`() {
        showScreen(memory1, memory2, memory3)

        card(memory2).performTouchInput { swipeLeft() }

        inDialog(memory2.title).assertIsDisplayed()
        inDialog(string(R.string.DeleteMemory)).assertIsDisplayed()
        assertEquals(emptyList(), deletedMemories)
    }

    @Test
    fun `확인창에서 삭제를 누르면 그 추억의 삭제를 한 번 요청하고 창이 닫힌다`() {
        showScreen(memory1, memory2, memory3)
        card(memory2).performTouchInput { swipeLeft() }

        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf(memory2), deletedMemories)
        composeRule.onNode(isDialog()).assertDoesNotExist()
    }

    @Test
    fun `확인창에서 취소를 누르면 삭제를 요청하지 않고 카드가 제자리로 돌아온다`() {
        showScreen(memory1, memory2, memory3)
        val left = card(memory2).getUnclippedBoundsInRoot().left
        card(memory2).performTouchInput { swipeLeft() }

        inDialog(string(R.string.Cancel)).performClick()

        assertEquals(emptyList(), deletedMemories)
        composeRule.onNode(isDialog()).assertDoesNotExist()
        card(memory2).assertLeftPositionInRootIsEqualTo(left)
    }

    @Test
    fun `카드를 천천히 절반보다 적게 밀면 확인창이 뜨지 않는다`() {
        showScreen(memory1, memory2, memory3)

        card(memory2).performTouchInput {
            swipe(start = center, end = center - Offset(width * 0.3f, 0f), durationMillis = 2_000)
        }

        composeRule.onNode(isDialog()).assertDoesNotExist()
    }

    @Test
    fun `카드를 오른쪽으로 밀면 확인창이 뜨지 않는다`() {
        showScreen(memory1, memory2, memory3)

        card(memory2).performTouchInput { swipeRight() }

        composeRule.onNode(isDialog()).assertDoesNotExist()
    }

    @Test
    fun `Route에서 카드를 누르면 그 추억의 번호가 전달된다`() {
        showRoute(FakeMemoryRepository(memory1, memory2, memory3))

        card(memory3).performClick()

        assertEquals(listOf(3), clickedIds)
    }

    @Test
    fun `Route에서 추억을 밀어 삭제하면 그 추억만 목록에서 없어진다`() {
        val repository = FakeMemoryRepository(memory1, memory2, memory3)
        showRoute(repository)

        card(memory2).performTouchInput { swipeLeft() }
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf(memory1, memory3), runBlocking { repository.getMemories() })
        card(memory1).assertIsDisplayed()
        composeRule.onNodeWithText(memory2.title).assertDoesNotExist()
        card(memory3).assertIsDisplayed()
    }

    private fun showScreen(vararg memories: DomainMemory) = composeRule.setContent {
        IndiaryTheme {
            MemoryMainScreen(
                onCardClick = { clickedIds += it },
                onCardSlide = { deletedMemories += it },
                memories = memories.toList(),
            )
        }
    }

    private fun showRoute(repository: FakeMemoryRepository) {
        val viewModel = MemoryMainViewModel(MemoryUseCase(repository))
        composeRule.setContent {
            IndiaryTheme { MemoryMainRoute(memoryMainViewModel = viewModel, onCardClick = { clickedIds += it }) }
        }
    }

    private fun card(memory: DomainMemory): SemanticsNodeInteraction =
        composeRule.onNode(hasText(memory.title) and hasClickAction())

    private fun inDialog(text: String): SemanticsNodeInteraction =
        composeRule.onNode(hasText(text) and hasAnyAncestor(isDialog()))

    private fun string(id: Int): String = RuntimeEnvironment.getApplication().getString(id)

    private companion object {
        const val NO_PHOTO = "사진을 추가 해보세요"
    }
}
