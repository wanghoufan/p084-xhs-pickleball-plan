package com.wanghoufan.pickleball

import android.content.Context

data class SavedUiState(
    val q: String = "",
    val ch: Int = 0,
    val sumOpen: Boolean = true,
    val scrollIndex: Int = 0,
    val scrollOffset: Int = 0
)

object UiStateStore {
    private const val PREF = "p084_android_ui"

    fun load(ctx: Context): SavedUiState {
        val p = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        return SavedUiState(
            q = p.getString("q", "") ?: "",
            ch = p.getInt("ch", 0).coerceAtLeast(0),
            sumOpen = p.getBoolean("sumOpen", true),
            scrollIndex = p.getInt("scrollIndex", 0).coerceAtLeast(0),
            scrollOffset = p.getInt("scrollOffset", 0).coerceAtLeast(0)
        )
    }

    fun save(ctx: Context, s: SavedUiState) {
        ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit()
            .putString("q", s.q)
            .putInt("ch", s.ch)
            .putBoolean("sumOpen", s.sumOpen)
            .putInt("scrollIndex", s.scrollIndex)
            .putInt("scrollOffset", s.scrollOffset)
            .apply()
    }
}
