package com.wanghoufan.pickleball

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.systemBars
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        VideoStore.mediaDir(this)
        enableEdgeToEdge()
        setContent {
            PickleTheme {
                PickleApp()
            }
        }
    }
}

@Composable
fun PickleApp() {
    val ctx = LocalContext.current
    val data = remember { LessonRepo.load(ctx) }
    val saved = remember { UiStateStore.load(ctx) }

    var q by remember { mutableStateOf(saved.q) }
    var ch by remember { mutableStateOf(saved.ch) }
    var sumOpen by remember { mutableStateOf(saved.sumOpen) }
    var selectedCode by remember { mutableStateOf<String?>(null) }
    var listState by remember {
        mutableStateOf(
            LazyListState(saved.scrollIndex, saved.scrollOffset)
        )
    }

    LaunchedEffect(listState, q, ch, sumOpen, selectedCode) {
        if (selectedCode == null) {
            snapshotFlow { listState.firstVisibleItemIndex to listState.firstVisibleItemScrollOffset }
                .collect { (i, o) ->
                    UiStateStore.save(ctx, SavedUiState(q, ch, sumOpen, i, o))
                }
        }
    }

    fun saveNow() {
        UiStateStore.save(
            ctx,
            SavedUiState(q, ch, sumOpen, listState.firstVisibleItemIndex, listState.firstVisibleItemScrollOffset)
        )
    }

    val selectedIndex = selectedCode?.let { code -> data.items.indexOfFirst { it.code == code } } ?: -1
    val selectedLesson = if (selectedIndex in data.items.indices) data.items[selectedIndex] else null

    Box(
        Modifier
            .fillMaxSize()
            .background(Bg)
            .windowInsetsPadding(WindowInsets.systemBars)
            .imePadding()
    ) {
        if (selectedLesson != null) {
            DetailScreen(
                data = data,
                lesson = selectedLesson,
                hasPrev = selectedIndex > 0,
                hasNext = selectedIndex < data.items.size - 1,
                onBack = { selectedCode = null },
                onPrev = {
                    if (selectedIndex > 0) selectedCode = data.items[selectedIndex - 1].code
                },
                onNext = {
                    if (selectedIndex < data.items.size - 1) selectedCode = data.items[selectedIndex + 1].code
                }
            )
        } else {
            ListScreen(
                data = data,
                q = q,
                onQChange = { newQ ->
                    q = newQ
                    listState = LazyListState(0, 0)
                    UiStateStore.save(ctx, SavedUiState(newQ, ch, sumOpen, 0, 0))
                },
                ch = ch,
                onChChange = { newCh ->
                    ch = newCh
                    listState = LazyListState(0, 0)
                    UiStateStore.save(ctx, SavedUiState(q, newCh, sumOpen, 0, 0))
                },
                sumOpen = sumOpen,
                onToggleSum = {
                    sumOpen = !sumOpen
                    UiStateStore.save(ctx, SavedUiState(q, ch, sumOpen, listState.firstVisibleItemIndex, listState.firstVisibleItemScrollOffset))
                },
                listState = listState,
                onShare = { lesson -> shareLesson(ctx, lesson) },
                onOpen = { lesson ->
                    saveNow()
                    selectedCode = lesson.code
                },
                onClearAll = {
                    q = ""
                    ch = 0
                    listState = LazyListState(0, 0)
                    UiStateStore.save(ctx, SavedUiState("", 0, sumOpen, 0, 0))
                }
            )
        }
    }
}
