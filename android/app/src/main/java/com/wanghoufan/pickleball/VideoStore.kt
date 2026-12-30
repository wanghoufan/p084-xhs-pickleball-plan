package com.wanghoufan.pickleball

import android.content.Context
import android.net.Uri
import java.io.File

data class SubtitleFile(val file: File, val lang: String)

/**
 * 视频来源（优先级从高到低）：
 * 1. 本机视频包：files/media/<编号>.mp4（可带外挂中英字幕 .zh.srt/.en.srt/.vtt）
 * 2. APK 内置精华片段：assets/clips/<编号>.mp4（离线可看，无字幕）
 * 都没有时详情页显示「视频待接入」。
 */
object VideoStore {
    fun mediaDir(ctx: Context): File = File(ctx.filesDir, "media").apply { if (!exists()) mkdirs() }

    fun videoFile(ctx: Context, code: String): File = File(mediaDir(ctx), "$code.mp4")

    fun hasVideo(ctx: Context, code: String): Boolean =
        videoFile(ctx, code).let { it.exists() && it.length() > 0L }

    /** APK 内置精华片段的 asset:/// URI；没有内置时返回 null。 */
    fun bundledClipUri(ctx: Context, code: String): Uri? {
        if (code.isEmpty()) return null
        val path = "clips/$code.mp4"
        return try {
            ctx.assets.openFd(path).close()
            Uri.parse("asset:///$path")
        } catch (e: Exception) {
            null
        }
    }

    fun subtitles(ctx: Context, code: String): List<SubtitleFile> {
        val dir = mediaDir(ctx)
        val out = ArrayList<SubtitleFile>()
        for (lang in listOf("zh", "en")) {
            for (ext in listOf("srt", "vtt")) {
                val f = File(dir, "$code.$lang.$ext")
                if (f.exists()) out.add(SubtitleFile(f, lang))
            }
        }
        return out
    }
}
