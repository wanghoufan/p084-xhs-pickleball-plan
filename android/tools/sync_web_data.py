#!/usr/bin/env python3
"""把网页版 pwa/data.js 与 pwa/index.html 的章节主题同步成安卓 assets/data.json。"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PWA_INDEX = ROOT / "pwa" / "index.html"
PWA_DATA = ROOT / "pwa" / "data.js"
OUT = ROOT / "android" / "app" / "src" / "main" / "assets" / "data.json"

def main():
    text = PWA_DATA.read_text(encoding="utf-8")
    m = re.search(r"window\.XHS_VIDEOS\s*=\s*(\[.*\])\s*;?", text, re.S)
    if not m:
        raise SystemExit("找不到 window.XHS_VIDEOS")
    items = json.loads(m.group(1))
    html = PWA_INDEX.read_text(encoding="utf-8")
    cm = re.search(r"var\s+CH_NAMES\s*=\s*\{([^}]*)\}", html, re.S)
    if not cm:
        raise SystemExit("找不到 CH_NAMES")
    chapters = {k: v for k, v in re.findall(r"(\d+)\s*:\s*'([^']*)'", cm.group(1))}
    out_items = []
    for it in items:
        out_items.append({
            "code": str(it.get("code", "")),
            "ch": int(it.get("ch", 0)),
            "title": str(it.get("title", "")),
            "id": str(it.get("id", "")),
            "token": str(it.get("token", "")),
            "summary": list(it.get("summary") or []),
        })
    assert len(out_items) == 235, f"期望 235 条，实际 {len(out_items)}"
    assert sum(1 for x in out_items if x["summary"]) == 154, "期望 154 条带总结"
    assert len(chapters) == 11, f"期望 11 章，实际 {len(chapters)}"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"items": out_items, "chapters": chapters}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已生成 {OUT}：{len(out_items)} 条，{sum(1 for x in out_items if x['summary'])} 条带总结，{len(chapters)} 章")

if __name__ == "__main__":
    main()
