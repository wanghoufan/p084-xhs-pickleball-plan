package com.wanghoufan.pickleball

import android.net.Uri
import androidx.activity.compose.BackHandler
import androidx.annotation.OptIn
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.media3.common.C
import androidx.media3.common.MediaItem
import androidx.media3.common.MimeTypes
import androidx.media3.common.util.UnstableApi
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.ui.AspectRatioFrameLayout
import androidx.media3.ui.PlayerView
import java.io.File

@Composable
fun DetailScreen(
    data: LessonData,
    lesson: Lesson,
    hasPrev: Boolean,
    hasNext: Boolean,
    onBack: () -> Unit,
    onPrev: () -> Unit,
    onNext: () -> Unit
) {
    BackHandler(onBack = onBack)

    Column(Modifier.fillMaxSize().background(Bg)) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .background(Card)
                .padding(horizontal = 6.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .clickable(onClick = onBack)
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(
                    imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                    contentDescription = "返回",
                    tint = Accent,
                    modifier = Modifier.size(20.dp)
                )
                Spacer(Modifier.width(2.dp))
                Text("返回", fontSize = 15.sp, fontWeight = FontWeight.SemiBold, color = Accent)
            }
            Spacer(Modifier.width(4.dp))
            Text(
                text = lessonDisplayTitle(lesson),
                fontSize = 14.5.sp,
                fontWeight = FontWeight.SemiBold,
                color = TextMain,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f)
            )
        }
        HorizontalDivider(color = Line)

        Column(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .verticalScroll(rememberScrollState())
        ) {
            VideoArea(lesson = lesson)
            Column(Modifier.padding(16.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .height(28.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .background(AccentWeak)
                            .padding(horizontal = 8.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            text = lesson.code.ifEmpty { "第${lesson.ch}章" },
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = Accent
                        )
                    }
                    Spacer(Modifier.width(10.dp))
                    Text(
                        text = lesson.title,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextMain
                    )
                }
                if (lesson.summary.isNotEmpty()) {
                    Spacer(Modifier.height(12.dp))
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
                } else {
                    Spacer(Modifier.height(10.dp))
                    Text("这条暂时没有总结", fontSize = 14.sp, color = Muted)
                }
                Spacer(Modifier.height(16.dp))
                Text(
                    text = "本机视频与字幕预留：files/media/${lesson.code}.mp4\n外挂字幕：${lesson.code}.zh.srt / ${lesson.code}.en.srt（横屏 16:9）",
                    fontSize = 11.5.sp,
                    lineHeight = 17.sp,
                    color = Muted
                )
            }
        }

        HorizontalDivider(color = Line)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .background(Card)
                .padding(horizontal = 12.dp, vertical = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            NavButton("上一条", enabled = hasPrev, onClick = onPrev, modifier = Modifier.weight(1f))
            NavButton("下一条", enabled = hasNext, onClick = onNext, modifier = Modifier.weight(1f))
        }
    }
}

@Composable
private fun VideoArea(lesson: Lesson) {
    val ctx = LocalContext.current
    val videoFile = remember(lesson.code) { VideoStore.videoFile(ctx, lesson.code) }
    val hasVideo = remember(lesson.code) { VideoStore.hasVideo(ctx, lesson.code) }
    val subtitles = remember(lesson.code) { VideoStore.subtitles(ctx, lesson.code) }
    val bundledClip = remember(lesson.code) { VideoStore.bundledClipUri(ctx, lesson.code) }

    Box(
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(16f / 9f)
            .background(Color(0xFF0C1210))
    ) {
        if (hasVideo) {
            LocalVideoPlayer(uri = Uri.fromFile(videoFile), subtitles = subtitles, modifier = Modifier.fillMaxSize())
        } else if (bundledClip != null) {
            LocalVideoPlayer(uri = bundledClip, subtitles = emptyList(), modifier = Modifier.fillMaxSize())
        } else {
            Column(
                modifier = Modifier.fillMaxSize().padding(20.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Icon(
                    imageVector = Icons.Default.PlayArrow,
                    contentDescription = null,
                    tint = Color.White.copy(alpha = 0.45f),
                    modifier = Modifier.size(52.dp)
                )
                Spacer(Modifier.height(4.dp))
                Text("视频待接入", color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                Spacer(Modifier.height(6.dp))
                Text(
                    text = "预留位：横屏 16:9 · 外挂中英字幕\n导入带中英字幕的视频包后可直接离线播放",
                    color = Color.White.copy(alpha = 0.72f),
                    fontSize = 13.sp,
                    lineHeight = 19.sp,
                    textAlign = TextAlign.Center
                )
            }
        }
    }
}

@OptIn(UnstableApi::class)
@Composable
private fun LocalVideoPlayer(uri: Uri, subtitles: List<SubtitleFile>, modifier: Modifier = Modifier) {
    val ctx = LocalContext.current
    val player = remember(uri.toString()) {
        ExoPlayer.Builder(ctx).build().apply {
            val builder = MediaItem.Builder().setUri(uri)
            if (subtitles.isNotEmpty()) {
                val configs = subtitles.map { s ->
                    val mime = if (s.file.extension.equals("vtt", true)) MimeTypes.TEXT_VTT else MimeTypes.APPLICATION_SUBRIP
                    MediaItem.SubtitleConfiguration.Builder(Uri.fromFile(s.file))
                        .setMimeType(mime)
                        .setLanguage(s.lang)
                        .setSelectionFlags(C.SELECTION_FLAG_DEFAULT)
                        .build()
                }
                builder.setSubtitleConfigurations(configs)
            }
            setMediaItem(builder.build())
            prepare()
        }
    }
    DisposableEffect(player) {
        onDispose { player.release() }
    }
    AndroidView(
        factory = { c ->
            PlayerView(c).apply {
                this.player = player
                useController = true
                resizeMode = AspectRatioFrameLayout.RESIZE_MODE_FIT
            }
        },
        modifier = modifier
    )
}

@Composable
private fun NavButton(label: String, enabled: Boolean, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val shape = RoundedCornerShape(12.dp)
    Box(
        modifier = modifier
            .height(44.dp)
            .clip(shape)
            .background(Card)
            .border(1.dp, Line, shape)
            .clickable(enabled = enabled, onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = label,
            fontSize = 14.sp,
            fontWeight = FontWeight.SemiBold,
            color = if (enabled) TextMain else TextMain.copy(alpha = 0.3f)
        )
    }
}
