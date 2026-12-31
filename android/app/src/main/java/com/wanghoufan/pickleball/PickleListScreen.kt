package com.wanghoufan.pickleball

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.graphics.BitmapFactory
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.Image
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.annotation.OptIn
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.ui.AspectRatioFrameLayout
import androidx.media3.ui.PlayerView

sealed interface ListRow {
    data class Header(val ch: Int) : ListRow
    data class Card(val lesson: Lesson) : ListRow
}

fun shareLesson(ctx: Context, lesson: Lesson) {
    val cm = ctx.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
    cm.setPrimaryClip(ClipData.newPlainText("匹克球教程分享", lessonShareText(lesson)))
    Toast.makeText(ctx, "已复制，去微信粘贴发送给同伴", Toast.LENGTH_SHORT).show()
}

@Composable
fun ListScreen(
    data: LessonData,
    q: String,
    onQChange: (String) -> Unit,
    ch: Int,
    onChChange: (Int) -> Unit,
    sumOpen: Boolean,
    onToggleSum: () -> Unit,
    listState: LazyListState,
    onShare: (Lesson) -> Unit,
    onOpen: (Lesson) -> Unit,
    onClearAll: () -> Unit
) {
    val rows = remember(data, q, ch) {
        val query = q.trim()
        val filtered = data.items.filter { it0 ->
            (ch == 0 || it0.ch == ch) &&
                (query.isEmpty() || it0.title.contains(query, ignoreCase = true) || it0.code.contains(query, ignoreCase = true))
        }
        val out = ArrayList<ListRow>(filtered.size + 12)
        var lastCh = -1
        for (it0 in filtered) {
            if (it0.ch != lastCh) {
                out.add(ListRow.Header(it0.ch))
                lastCh = it0.ch
            }
            out.add(ListRow.Card(it0))
        }
        out
    }

    Column(Modifier.fillMaxSize().background(Bg)) {
        Column(
            Modifier
                .fillMaxWidth()
                .background(Bg)
                .padding(horizontal = 16.dp)
                .padding(top = 6.dp, bottom = 4.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    modifier = Modifier
                        .height(42.dp)
                        .clip(RoundedCornerShape(12.dp))
                        .background(Card)
                        .border(1.dp, Line, RoundedCornerShape(12.dp))
                        .clickable(onClick = onToggleSum)
                        .padding(horizontal = 12.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        text = if (sumOpen) "关闭总结" else "展开总结",
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextMain,
                        maxLines = 1
                    )
                }
                Spacer(Modifier.width(8.dp))
                SearchBox(q = q, onQChange = onQChange, modifier = Modifier.weight(1f))
            }
            Spacer(Modifier.height(8.dp))
            ChapterChips(data = data, ch = ch, onChChange = onChChange)
            Spacer(Modifier.height(4.dp))
        }

        if (rows.isEmpty()) {
            Column(
                Modifier.fillMaxSize().padding(horizontal = 20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Text("没有找到匹配的视频", fontSize = 14.5.sp, color = Muted)
                Spacer(Modifier.height(14.dp))
                Box(
                    Modifier
                        .height(40.dp)
                        .clip(RoundedCornerShape(50))
                        .border(1.dp, Accent, RoundedCornerShape(50))
                        .clickable(onClick = onClearAll)
                        .padding(horizontal = 18.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Text("清空搜索和章节筛选", fontSize = 14.sp, fontWeight = FontWeight.SemiBold, color = Accent)
                }
            }
        } else {
            LazyColumn(
                state = listState,
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                items(
                    items = rows,
                    key = { row ->
                        when (row) {
                            is ListRow.Header -> "h-${row.ch}"
                            is ListRow.Card -> "c-${row.lesson.code}"
                        }
                    }
                ) { row ->
                    when (row) {
                        is ListRow.Header -> ChapterHeader(row.ch, data.chapters[row.ch] ?: "")
                        is ListRow.Card -> LessonCard(
                            lesson = row.lesson,
                            sumOpen = sumOpen,
                            onShare = { onShare(row.lesson) },
                            onOpen = { onOpen(row.lesson) }
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SearchBox(q: String, onQChange: (String) -> Unit, modifier: Modifier = Modifier) {
    Row(
        modifier = modifier
            .height(42.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(Card)
            .border(1.dp, Line, RoundedCornerShape(12.dp))
            .padding(start = 10.dp, end = 4.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            imageVector = Icons.Default.Search,
            contentDescription = null,
            tint = Muted,
            modifier = Modifier.size(18.dp)
        )
        Spacer(Modifier.width(6.dp))
        Box(Modifier.weight(1f)) {
            if (q.isEmpty()) {
                Text(
                    text = "搜索标题或编号，如：发球、3-2",
                    fontSize = 15.sp,
                    color = Placeholder,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
            }
            BasicTextField(
                value = q,
                onValueChange = onQChange,
                singleLine = true,
                textStyle = TextStyle(fontSize = 15.sp, color = TextMain),
                cursorBrush = SolidColor(Accent),
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                modifier = Modifier.fillMaxWidth()
            )
        }
        if (q.isNotEmpty()) {
            Box(
                Modifier
                    .size(34.dp)
                    .clip(CircleShape)
                    .clickable { onQChange("") },
                contentAlignment = Alignment.Center
            ) {
                Text("×", fontSize = 22.sp, color = Muted)
            }
        }
    }
}

@Composable
private fun ChapterChips(data: LessonData, ch: Int, onChChange: (Int) -> Unit) {
    val counts = remember(data) { data.chapterCounts }
    val labels = remember(data) { listOf(0) + counts.keys.sorted() }
    val chipsState = rememberLazyListState(
        initialFirstVisibleItemIndex = (labels.indexOf(ch) - 1).coerceAtLeast(0)
    )
    LaunchedEffect(ch) {
        val idx = labels.indexOf(ch)
        if (idx >= 0) chipsState.animateScrollToItem((idx - 1).coerceAtLeast(0))
    }
    LazyRow(
        state = chipsState,
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        items(labels) { c ->
            if (c == 0) {
                Chip(label = "全部", count = data.items.size, selected = ch == 0, onClick = { onChChange(0) })
            } else {
                Chip(label = "第 $c 章", count = counts[c] ?: 0, selected = ch == c, onClick = { onChChange(c) })
            }
        }
    }
}

@Composable
private fun Chip(label: String, count: Int, selected: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(50)
    Row(
        modifier = Modifier
            .height(32.dp)
            .clip(shape)
            .background(if (selected) Accent else Card)
            .border(1.dp, if (selected) Accent else Line, shape)
            .clickable(onClick = onClick)
            .padding(horizontal = 13.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = label,
            fontSize = 13.sp,
            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Medium,
            color = if (selected) androidx.compose.ui.graphics.Color.White else TextMain,
            maxLines = 1
        )
        Spacer(Modifier.width(3.dp))
        Text(
            text = count.toString(),
            fontSize = 12.sp,
            color = if (selected) androidx.compose.ui.graphics.Color.White.copy(alpha = 0.82f) else Muted,
            maxLines = 1
        )
    }
}

@Composable
private fun ChapterHeader(ch: Int, name: String) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(top = 10.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            Modifier
                .clip(RoundedCornerShape(6.dp))
                .background(AccentWeak)
                .padding(horizontal = 7.dp, vertical = 2.dp)
        ) {
            Text("第 $ch 章", fontSize = 12.sp, fontWeight = FontWeight.Bold, color = Accent)
        }
        Spacer(Modifier.width(8.dp))
        Text(name, fontSize = 16.sp, fontWeight = FontWeight.Bold, color = TextMain)
    }
}

@Composable
private fun LessonCard(lesson: Lesson, sumOpen: Boolean, onShare: () -> Unit, onOpen: () -> Unit) {
    val ctx = LocalContext.current
    val clipUri = remember(lesson.code) { VideoStore.bundledClipUri(ctx, lesson.code) }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(14.dp))
            .background(Card)
            .border(1.dp, Line, RoundedCornerShape(14.dp))
            .clickable(onClick = onOpen)
            .padding(12.dp)
    ) {
        Row(verticalAlignment = Alignment.Top) {
            Box(
                modifier = Modifier
                    .height(28.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(if (lesson.code.isEmpty()) Line else AccentWeak)
                    .padding(horizontal = 8.dp),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = lesson.code.ifEmpty { "第${lesson.ch}章" },
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    color = if (lesson.code.isEmpty()) Muted else Accent,
                    maxLines = 1
                )
            }
            Spacer(Modifier.width(11.dp))
            Text(
                text = lesson.title,
                fontSize = 15.5.sp,
                fontWeight = FontWeight.SemiBold,
                lineHeight = 22.sp,
                color = TextMain,
                modifier = Modifier.weight(1f).padding(top = 2.dp)
            )
            Spacer(Modifier.width(8.dp))
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(
                    modifier = Modifier
                        .size(34.dp)
                        .clip(CircleShape)
                        .background(Card)
                        .border(1.dp, Line, CircleShape)
                        .clickable(onClick = onShare),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.Share,
                        contentDescription = "分享 ${lesson.code}",
                        tint = Accent,
                        modifier = Modifier.size(17.dp)
                    )
                }
                Box(
                    modifier = Modifier
                        .size(34.dp)
                        .clip(CircleShape)
                        .background(AccentWeak)
                        .clickable { openLessonInXiaohongshu(ctx, lesson) },
                    contentAlignment = Alignment.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.PlayArrow,
                        contentDescription = "在小红书打开 ${lesson.code}",
                        tint = Accent,
                        modifier = Modifier.size(18.dp)
                    )
                }
            }
        }
        if (sumOpen && clipUri != null) {
            Spacer(Modifier.height(10.dp))
            InlineClip(code = lesson.code, uri = clipUri)
        }
        if (sumOpen && lesson.summary.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                lesson.summary.forEachIndexed { idx, line ->
                    Row(Modifier.fillMaxWidth()) {
                        Text(
                            text = "${idx + 1}.",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold,
                            color = Accent,
                            lineHeight = 27.5.sp,
                            modifier = Modifier.width(26.dp)
                        )
                        Text(
                            text = line,
                            fontSize = 17.sp,
                            lineHeight = 27.5.sp,
                            color = SummaryText,
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }
        }
    }
}


@OptIn(UnstableApi::class)
@Composable
private fun InlineClip(code: String, uri: Uri) {
    val ctx = LocalContext.current
    val poster = remember(code) {
        try {
            ctx.assets.open("clips/$code.jpg").use { BitmapFactory.decodeStream(it)?.asImageBitmap() }
        } catch (e: Exception) {
            null
        }
    }
    var started by remember(code) { mutableStateOf(false) }
    var playing by remember(code) { mutableStateOf(false) }
    val player = remember(code) {
        ExoPlayer.Builder(ctx).build().apply {
            setMediaItem(MediaItem.fromUri(uri))
            repeatMode = Player.REPEAT_MODE_ONE
            prepare()
        }
    }
    DisposableEffect(player) {
        val listener = object : Player.Listener {
            override fun onIsPlayingChanged(isPlaying: Boolean) {
                playing = isPlaying
            }
        }
        player.addListener(listener)
        onDispose {
            player.removeListener(listener)
            player.release()
        }
    }
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(16f / 9f)
            .clip(RoundedCornerShape(10.dp))
            .background(Color(0xFF0C1210))
            .clickable {
                if (!started) {
                    started = true
                    player.play()
                } else if (player.isPlaying) {
                    player.pause()
                } else {
                    player.play()
                }
            },
        contentAlignment = Alignment.Center
    ) {
        if (started) {
            AndroidView(
                factory = { c ->
                    PlayerView(c).apply {
                        this.player = player
                        useController = false
                        resizeMode = AspectRatioFrameLayout.RESIZE_MODE_FIT
                    }
                },
                modifier = Modifier.fillMaxSize()
            )
        } else if (poster != null) {
            Image(
                bitmap = poster,
                contentDescription = "$code 精华片段封面",
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize()
            )
        }
        if (!started || !playing) {
            Box(
                modifier = Modifier
                    .size(58.dp)
                    .clip(CircleShape)
                    .background(Accent.copy(alpha = 0.88f)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = Icons.Default.PlayArrow,
                    contentDescription = "播放 $code 片段",
                    tint = Color.White,
                    modifier = Modifier.size(30.dp)
                )
            }
        }
    }
}
