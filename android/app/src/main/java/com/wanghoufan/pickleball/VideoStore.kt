package com.wanghoufan.pickleball

import android.content.Context
import java.io.File

data class SubtitleFile(val file: File, val lang: String)

/**
 * 本地视频包预留位：
 * 视频：files/media/<编号>.mp4
 * 外挂字幕：files/media/<编号>.zh.srt / <编号>.en.srt（也支持 .vtt）
 * 当前版本不预置任何视频，文件不存在时详情页显示「视频待接入」。
 */
object VideoStore {
    fun mediaDir(ctx: Context): File = File(ctx.filesDir, "media").apply { if (!exists()) mkdirs() }

    fun videoFile(ctx: Context, code: String): File = File(mediaDir(ctx), "$code.mp4")

    fun hasVideo(ctx: Context, code: String): Boolean =
        videoFile(ctx, code).let { it.exists() && it.length() > 0L }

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
