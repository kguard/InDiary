package com.kguard.indiary.feature.person.screen

import androidx.compose.runtime.Composable
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import androidx.compose.ui.test.hasAnyAncestor
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isDialog
import androidx.compose.ui.test.junit4.StateRestorationTester
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeLeft
import androidx.compose.ui.unit.dp
import androidx.lifecycle.SavedStateHandle
import com.kguard.indiary.core.designsystem.R
import com.kguard.indiary.core.designsystem.theme.IndiaryTheme
import com.kguard.indiary.core.domain.MemoryUseCase
import com.kguard.indiary.core.domain.PersonUseCase
import com.kguard.indiary.core.model.DomainMemory
import com.kguard.indiary.core.model.DomainPerson
import com.kguard.indiary.core.testing.FakeMemoryRepository
import com.kguard.indiary.core.testing.FakePersonRepository
import com.kguard.indiary.core.testing.sampleMemory
import com.kguard.indiary.core.testing.samplePerson
import com.kguard.indiary.feature.person.viewmodel.PersonDetailViewModel
import kotlinx.coroutines.runBlocking
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.shadows.ShadowToast
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

@RunWith(RobolectricTestRunner::class)
class PersonDetailScreenTest {
    @get:Rule
    val composeRule = createComposeRule()

    private val person = samplePerson(1)
    private val memory1 = sampleMemory(1, personId = 1)
    private val memory2 = sampleMemory(2, personId = 1)
    private val events = mutableListOf<Any>()

    @Test
    fun `이름이 화면 위쪽과 특징 탭에 보인다`() {
        showScreen()

        val names = composeRule.onAllNodesWithText(person.name).assertCountEquals(2)
        val tab = composeRule.onNodeWithText(MEMORY_TAB).getUnclippedBoundsInRoot()
        assertTrue(names[0].getUnclippedBoundsInRoot().bottom <= tab.top)
        assertValue(R.string.NameTitle, person.name)
    }

    @Test
    fun `특징 탭에 생년월일과 나이와 메모가 보인다`() {
        showScreen()

        assertValue(R.string.BirthTitle, "19910101")
        assertValue(R.string.AgeTitle, AGE)
        assertValue(R.string.MemoTitle, "사람 메모1")
    }

    @Test
    fun `성별이 0이면 남자로 보인다`() {
        showScreen(person.copy(gender = 0))

        assertValue(R.string.GenderTitle, "남자")
    }

    @Test
    fun `성별이 1이면 여자로 보인다`() {
        showScreen(person.copy(gender = 1))

        assertValue(R.string.GenderTitle, "여자")
    }

    @Test
    fun `성별이 0이나 1이 아니면 표기 안함으로 보인다`() {
        showScreen(person.copy(gender = 2))

        assertValue(R.string.GenderTitle, "표기 안함")
    }

    @Test
    fun `메모가 null이면 메모 칸이 비어 있다`() {
        showScreen(person.copy(memo = null))

        assertValue(R.string.MemoTitle, "")
    }

    @Test
    fun `뒤로 가기 버튼을 누르면 뒤로 가기만 요청한다`() {
        showScreen()

        iconButton(BACK_BUTTON).performClick()

        assertEquals(listOf<Any>(BACK), events)
    }

    @Test
    fun `수정 버튼을 누르면 수정만 요청한다`() {
        showScreen()

        iconButton(UPDATE_BUTTON).performClick()

        assertEquals(listOf<Any>(UPDATE), events)
    }

    @Test
    fun `삭제 버튼을 누르면 확인창이 뜨고 취소하면 삭제를 요청하지 않는다`() {
        showScreen()

        iconButton(DELETE_BUTTON).performClick()
        inDialog(person.name).assertIsDisplayed()
        inDialog(string(R.string.DeletePerson)).assertIsDisplayed()
        inDialog(string(R.string.Cancel)).performClick()

        composeRule.onNode(isDialog()).assertDoesNotExist()
        assertEquals(emptyList(), events)
    }

    @Test
    fun `추억이 없는 사람은 확인창에서 삭제를 누르면 그 사람의 삭제를 요청한다`() {
        showScreen()

        iconButton(DELETE_BUTTON).performClick()
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf<Any>(person), events)
        assertNull(ShadowToast.getLatestToast())
        composeRule.onNode(isDialog()).assertDoesNotExist()
    }

    @Test
    fun `추억이 있는 사람은 삭제를 요청하지 않고 삭제할 수 없다는 안내가 뜬다`() {
        showScreen(memories = listOf(memory1))

        iconButton(DELETE_BUTTON).performClick()
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(emptyList(), events)
        assertEquals("삭제 할 수 없습니다.", ShadowToast.getTextOfLatestToast())
    }

    @Test
    fun `특징 탭의 화면을 왼쪽으로 밀면 추억 탭으로 바뀐다`() {
        showScreen(memories = listOf(memory1))

        composeRule.onRoot().performTouchInput { swipeLeft() }

        composeRule.onNodeWithText(MEMORY_TAB).assertIsSelected()
        card(memory1).assertIsDisplayed()
    }

    @Test
    fun `추억 탭을 누르면 추억 목록이 보이고 카드를 누르면 그 추억의 번호가 전달된다`() {
        showScreen(memories = listOf(memory1, memory2))

        composeRule.onNodeWithText(MEMORY_TAB).performClick()
        card(memory1).assertIsDisplayed()
        card(memory2).performClick()

        assertEquals(listOf<Any>(2), events)
    }

    @Test
    fun `추억 탭에서 카드를 왼쪽으로 밀고 삭제를 누르면 그 추억의 삭제를 요청한다`() {
        showScreen(memories = listOf(memory1, memory2))
        composeRule.onNodeWithText(MEMORY_TAB).performClick()

        card(memory2).performTouchInput { swipeLeft() }
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf<Any>(memory2), events)
    }

    @Test
    fun `추억 탭을 보는 중에 화면이 다시 만들어져도 추억 탭이 유지된다`() {
        val restorationTester = StateRestorationTester(composeRule)
        restorationTester.setContent { Screen(person, listOf(memory1)) }
        composeRule.onNodeWithText(MEMORY_TAB).performClick()

        restorationTester.emulateSavedInstanceStateRestore()

        composeRule.onNodeWithText(MEMORY_TAB).assertIsSelected()
        card(memory1).assertIsDisplayed()
    }

    @Test
    fun `Route를 열면 그 사람의 정보와 나이와 추억이 보인다`() {
        val birth = LocalDate.now().minusYears(20).format(DateTimeFormatter.BASIC_ISO_DATE)
        val memories = FakeMemoryRepository(memory1, sampleMemory(2, personId = 2))
        showRoute(FakePersonRepository(person.copy(birth = birth), samplePerson(2)), memories)

        assertValue(R.string.NameTitle, person.name)
        assertValue(R.string.BirthTitle, birth)
        assertValue(R.string.AgeTitle, "20")
        composeRule.onNodeWithText(MEMORY_TAB).performClick()
        card(memory1).assertIsDisplayed()
        composeRule.onNodeWithText(memory2.title).assertDoesNotExist()
    }

    @Test
    fun `Route에서 추억을 밀어 삭제하면 그 추억만 추억 탭의 목록에서 없어진다`() {
        val memories = FakeMemoryRepository(memory1, memory2)
        showRoute(FakePersonRepository(person), memories)
        composeRule.onNodeWithText(MEMORY_TAB).performClick()

        card(memory1).performTouchInput { swipeLeft() }
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf(memory2), runBlocking { memories.getMemories() })
        composeRule.onNodeWithText(memory1.title).assertDoesNotExist()
        card(memory2).assertIsDisplayed()
    }

    @Test
    fun `Route에서 추억이 없는 사람을 삭제하면 저장된 데이터에서 없어지고 화면을 닫는다`() {
        val persons = FakePersonRepository(person, samplePerson(2))
        showRoute(persons, FakeMemoryRepository())

        iconButton(DELETE_BUTTON).performClick()
        inDialog(string(R.string.Delete)).performClick()

        assertEquals(listOf(samplePerson(2)), runBlocking { persons.getPersons() })
        assertEquals(listOf<Any>(CLOSE), events)
    }

    private fun showScreen(person: DomainPerson = this.person, memories: List<DomainMemory> = emptyList()) =
        composeRule.setContent { Screen(person, memories) }

    @Composable
    private fun Screen(person: DomainPerson, memories: List<DomainMemory>) = IndiaryTheme {
        PersonDetailScreen(
            person = person,
            age = AGE,
            memories = memories,
            onCardClick = { events += it },
            onCardSlide = { events += it },
            onUpdateClick = { events += UPDATE },
            onDeleteClick = { events += it },
            onBackClick = { events += BACK },
        )
    }

    private fun showRoute(persons: FakePersonRepository, memories: FakeMemoryRepository) {
        val viewModel = PersonDetailViewModel(
            personUseCase = PersonUseCase(persons),
            memoryUseCase = MemoryUseCase(memories),
            savedStateHandle = SavedStateHandle(mapOf("personId" to 1)),
        )
        composeRule.setContent {
            IndiaryTheme {
                PersonDetailRoute(
                    personDetailViewModel = viewModel,
                    onUpdateClick = { events += UPDATE },
                    onCardClick = { events += it },
                    onDeleteClick = { events += CLOSE },
                    onBackClick = { events += BACK },
                    personId = 1,
                )
            }
        }
    }

    /** [title] 바로 오른쪽에 [value]가 보이는지 확인한다. */
    private fun assertValue(title: Int, value: String) {
        val titleBounds = composeRule.onNodeWithText(string(title)).assertIsDisplayed().getUnclippedBoundsInRoot()
        val values = composeRule.onAllNodesWithText(value)
        val count = values.fetchSemanticsNodes().size
        val beside = (0 until count).map { values[it].getUnclippedBoundsInRoot() }.any {
            it.left - titleBounds.right in 0.dp..24.dp && it.top - titleBounds.top in 0.dp..24.dp
        }
        assertTrue(beside, "`${string(title)}` 오른쪽에 `$value`가 없다")
    }

    /** 뒤로 가기, 수정, 삭제 버튼에는 문자열이 없어 화면에 놓인 순서로 찾는다. */
    private fun iconButton(index: Int): SemanticsNodeInteraction = composeRule.onAllNodes(
        hasClickAction() and SemanticsMatcher("문자열이 없다") { SemanticsProperties.Text !in it.config }
    )[index]

    private fun card(memory: DomainMemory): SemanticsNodeInteraction =
        composeRule.onNode(hasText(memory.title) and hasClickAction())

    private fun inDialog(text: String): SemanticsNodeInteraction =
        composeRule.onNode(hasText(text) and hasAnyAncestor(isDialog()))

    private fun string(id: Int): String = RuntimeEnvironment.getApplication().getString(id)

    private companion object {
        const val MEMORY_TAB = "추억"
        const val AGE = "35"
        const val BACK_BUTTON = 0
        const val UPDATE_BUTTON = 1
        const val DELETE_BUTTON = 2
        const val BACK = "뒤로 가기"
        const val UPDATE = "수정"
        const val CLOSE = "화면 닫기"
    }
}
