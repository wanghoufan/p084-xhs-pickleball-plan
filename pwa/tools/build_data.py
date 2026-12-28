#!/usr/bin/env python3
"""从项目根目录的 xhs_notes.json + 同步硬盘的整理文稿生成 pwa/data.js（window.XHS_VIDEOS）。

用法：
    python3 pwa/tools/build_data.py
    python3 pwa/tools/build_data.py --notes-dir "/Volumes/三星/H-DL-OB笔记/006网球匹克球/已整理/匹克球教程"

规则：
- 顺序沿用 xhs_notes.json（课程编号 1-1 → 11-12 从旧到新）。
- 章节号与编号从标题中解析（如 "1-1 热身流程"、"匹克球笔记：1-3脚误规则" → 1-3）。
- 个别标题无编号（如 "匹克球：第三拍吊球发球机练习"），章节号沿用上一条，编号留空。
- 校验：解析出的章节号必须单调不减，否则报错退出，避免脏数据上线。

总结（summary）：
- 来源 = 同步硬盘「已整理/匹克球教程」下 Ben Johns 系列的 7 个子目录，每个 .md 里 `## 本课总结` 下的编号条目。
- 子目录 → 小红书章节按内容对齐（不是按目录序号）：
    1.Ben Johns 匹克球基础            → 第 1 章
    2.Ben Johns 匹克球进攻o           → 第 2 章
    6.Ben Johns&Collin Johns匹克球重置o → 第 3 章
    3.匹克球反击o                     → 第 4 章
    5.匹克球丁克o                     → 第 5 章
    7.匹克球假动作o                   → 第 6 章
    4.匹克球抽球o                     → 第 7 章
  【礼包】本约翰斯全天纪实 与「匹克球国内教程」在 235 条小红书视频里没有对应条目，不取。
- 文件名前缀数字 = 该章内的小节编号（"6第三拍抽球基本要领.md" → 1-6）。
- 同一编号有多份文件（整理时留下的重复稿）时：优先选总结为纯中文的版本，其次选修改时间更新、体积更大的。
- 文稿目录不可用（硬盘没挂载）时不报错退出：沿用现有 pwa/data.js 里已写入的 summary。
"""
import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "xhs_notes.json"
OUT = ROOT / "pwa" / "data.js"
DEFAULT_NOTES_DIR = "/Volumes/三星/H-DL-OB笔记/006网球匹克球/已整理/匹克球教程"

CODE_RE = re.compile(r"(\d{1,2})\s*-\s*(\d{1,2})")
# 目录名 → 小红书章节号（按内容核对得出，见上方说明）
FOLDER_TO_CH = {
    "1.Ben Johns 匹克球基础": 1,
    "2.Ben Johns 匹克球进攻o": 2,
    "6.Ben Johns&Collin Johns匹克球重置o": 3,
    "3.匹克球反击o": 4,
    "5.匹克球丁克o": 5,
    "7.匹克球假动作o": 6,
    "4.匹克球抽球o": 7,
}
FILE_RE = re.compile(r"^(\d+)\.?\s*(.*?)\.md$")
ITEM_RE = re.compile(r"^\d+[.、]\s*")


def norm_title(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\s\-_.·、,，:：&＆?？()（）]+", "", s)


def read_summary(path: Path):
    """取 `## 本课总结` 标题下、到下一个标题或分隔线为止的编号条目，返回纯文本列表。"""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    out, on = [], False
    for line in text.splitlines():
        if re.match(r"^##\s*本课总结\s*$", line):
            on = True
            continue
        if on:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#") or s == "---":
                break
            out.append(ITEM_RE.sub("", s))
    return out or None


def is_clean_zh(points) -> bool:
    """总结里出现成串英文单词视为机器混杂稿（整理遗留），降级处理。"""
    return not re.search(r"[A-Za-z]{3,}", " ".join(points))


def load_summaries(notes_dir: Path):
    """返回 ({(ch, num): [points]}, [(ch, num, label, filename)])。"""
    result, report = {}, []
    for folder, ch in FOLDER_TO_CH.items():
        dp = notes_dir / folder
        if not dp.is_dir():
            print(f"缺少子目录：{dp}", file=sys.stderr)
            return None
        groups = {}
        for name in sorted(os.listdir(dp)):
            if name.startswith("._") or not name.endswith(".md"):
                continue
            m = FILE_RE.match(name)
            if not m:
                continue
            num, label = int(m.group(1)), m.group(2).strip()
            pts = read_summary(dp / name)
            if not pts:
                print(f"无「本课总结」跳过：{name}", file=sys.stderr)
                continue
            st = (dp / name).stat()
            key = (0 if is_clean_zh(pts) else 1, -st.st_mtime, -st.st_size)
            if num not in groups or key < groups[num][0]:
                groups[num] = (key, pts, name, label)
        for num, (_, pts, name, label) in groups.items():
            result[(ch, num)] = pts
            report.append((ch, num, label, name))
    return result, report


def existing_summaries():
    """从现有 data.js 里取回 summary（硬盘未挂载时的兜底）。"""
    if not OUT.exists():
        return {}
    raw = OUT.read_text(encoding="utf-8")
    m = re.search(r"window\.XHS_VIDEOS\s*=\s*(\[.*\])\s*;", raw, re.S)
    if not m:
        return {}
    try:
        old = json.loads(m.group(1))
    except json.JSONDecodeError:
        return {}
    return {it["id"]: it.get("summary") for it in old if it.get("summary")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes-dir", default=os.environ.get("PICKLEBALL_NOTES_DIR", DEFAULT_NOTES_DIR))
    args = ap.parse_args()

    notes = json.loads(SRC.read_text(encoding="utf-8"))
    items, by_code = [], {}
    last_ch = 0
    for idx, n in enumerate(notes, 1):
        title = n["title"].strip()
        m = CODE_RE.search(title)
        if m:
            ch, sub = int(m.group(1)), int(m.group(2))
            if ch < last_ch:
                print(f"章节号倒退：第 {idx} 条 {title!r} → {ch}-{sub}（上一条 {last_ch}）", file=sys.stderr)
                return 1
            last_ch = ch
            code = f"{ch}-{sub}"
        else:
            ch, sub, code = (last_ch or 1), None, ""
        it = {"code": code, "ch": ch, "title": title, "id": n["noteId"], "token": n["token"]}
        items.append(it)
        if sub is not None:
            by_code[(ch, sub)] = it

    notes_dir = Path(args.notes_dir)
    if notes_dir.is_dir():
        loaded = load_summaries(notes_dir)
        if loaded is None:
            return 1
        summaries, report = loaded
        for (ch, num), pts in sorted(summaries.items()):
            it = by_code.get((ch, num))
            if it:
                it["summary"] = pts
        with_sum = sum(1 for it in items if it.get("summary"))
        bad_title = []
        for ch, num, label, name in report:
            it = by_code.get((ch, num))
            if not it:
                continue
            wt = norm_title(re.sub(r"^\s*.*?\d{1,2}\s*-\s*\d{1,2}\s*", "", it["title"]))
            nl = norm_title(label)
            if not (nl and (nl in wt or wt in nl or nl == wt)):
                bad_title.append(f"{ch}-{num}: 文稿「{label}」 vs 视频「{it['title']}」")
        print(f"总结覆盖：{with_sum} / {len(items)} 条视频（文稿 {len(report)} 份）")
        if bad_title:
            print("标题不完全一致的已按编号对齐（人工复核项）：")
            for b in bad_title:
                print("  -", b)
    else:
        print(f"文稿目录不可用（{notes_dir}），沿用现有 data.js 的 summary", file=sys.stderr)
        old = existing_summaries()
        for it in items:
            s = old.get(it["id"])
            if s:
                it["summary"] = s
        print(f"沿用总结：{sum(1 for it in items if it.get('summary'))} / {len(items)} 条")

    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    OUT.write_text(
        "// 由 pwa/tools/build_data.py 从 xhs_notes.json 生成，请勿手工编辑\n"
        f"window.XHS_VIDEOS = {payload};\n",
        encoding="utf-8",
    )
    n_sum = sum(1 for it in items if it.get("summary"))
    print(f"写入 {OUT.relative_to(ROOT)}：{len(items)} 条（含总结 {n_sum} 条），{OUT.stat().st_size} 字节")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())