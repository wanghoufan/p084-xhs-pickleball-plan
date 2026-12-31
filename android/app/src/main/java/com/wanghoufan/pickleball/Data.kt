package com.wanghoufan.pickleball

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import org.json.JSONObject

data class Lesson(
    val code: String,
    val ch: Int,
    val title: String,
    val id: String,
    val token: String,
    val summary: List<String>
)

data class LessonData(
    val items: List<Lesson>,
    val chapters: Map<Int, String>
) {
    val chapterCounts: Map<Int, Int> get() = items.groupingBy { it.ch }.eachCount()
}

object LessonRepo {
    @Volatile
    private var cached: LessonData? = null

    fun load(ctx: Context): LessonData {
        cached?.let { return it }
        val txt = ctx.assets.open("data.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
        val root = JSONObject(txt)
        val arr = root.getJSONArray("items")
        val items = ArrayList<Lesson>(arr.length())
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            val sumArr = o.optJSONArray("summary")
            val sums = ArrayList<String>()
            if (sumArr != null) {
                for (j in 0 until sumArr.length()) sums.add(sumArr.getString(j))
            }
            items.add(
                Lesson(
                    code = o.optString("code", ""),
                    ch = o.optInt("ch", 0),
                    title = o.optString("title", ""),
                    id = o.optString("id", ""),
                    token = o.optString("token", ""),
                    summary = sums
                )
            )
        }
        val chObj = root.getJSONObject("chapters")
        val chapters = mutableMapOf<Int, String>()
        val keys = chObj.keys()
        while (keys.hasNext()) {
            val k = keys.next()
            val ch = k.toIntOrNull() ?: continue
            chapters[ch] = chObj.getString(k)
        }
        val data = LessonData(items, chapters)
        cached = data
        return data
    }
}

const val WEB_BASE = "https://wanghoufan.github.io/p084-xhs-pickleball-plan/"

/* 只有右侧播放键会调用：用小红书官方 Deeplink 的 video_feed 入口直达视频笔记；
   App 未安装或无法唤起时，回退到小红书官方笔记页。 */
fun openLessonInXiaohongshu(ctx: Context, lesson: Lesson) {
    val id = lesson.id
    if (id.isBlank()) return
    val token = Uri.encode(lesson.token)
    val appUri = Uri.parse("xhsdiscover://video_feed/$id?xsec_token=$token&xsec_source=pc_user")
    val webUri = Uri.parse("https://www.xiaohongshu.com/explore/$id?xsec_token=$token&xsec_source=pc_user")
    try {
        ctx.startActivity(Intent(Intent.ACTION_VIEW, appUri))
    } catch (e: ActivityNotFoundException) {
        try {
            ctx.startActivity(Intent(Intent.ACTION_VIEW, webUri))
        } catch (_: Exception) {
            Toast.makeText(ctx, "没有找到小红书或浏览器", Toast.LENGTH_SHORT).show()
        }
    } catch (_: Exception) {
        Toast.makeText(ctx, "打开小红书失败", Toast.LENGTH_SHORT).show()
    }
}

fun lessonDisplayTitle(l: Lesson): String =
    if (l.code.isNotEmpty() && !l.title.contains(l.code)) "${l.code} ${l.title}" else l.title

fun lessonDeepLink(l: Lesson): String =
    if (l.code.isNotEmpty()) WEB_BASE + "#c=" + Uri.encode(l.code) else WEB_BASE

fun lessonShareText(l: Lesson): String {
    val sb = StringBuilder()
    sb.append("【").append(lessonDisplayTitle(l)).append("】匹克球教程")
    if (l.summary.isNotEmpty()) {
        sb.append("\n\n")
        l.summary.forEachIndexed { idx, s ->
            if (idx > 0) sb.append('\n')
            sb.append(idx + 1).append(". ").append(s)
        }
    }
    sb.append("\n\n👉 点开直达这条：\n\n").append(lessonDeepLink(l))
    return sb.toString()
}
