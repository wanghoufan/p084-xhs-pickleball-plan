#!/usr/bin/env python3
"""匹克球教程 PWA · 精华片段选段小工具（本地运行）

用法：
  1. 把原视频放进任意本地目录（文件名最好带编号，如 1-1.mp4、1-2 准备姿势.mp4）
  2. 运行：
       python3 pwa/tools/clip_tool.py --videos "/path/to/原视频目录"
     可选 --port 8150（默认）
  3. 浏览器打开 http://127.0.0.1:8150

操作：
  - 左侧点视频开始看；播放时按 I 设起点、按 O 设止点，空格播放/暂停，←/→ 微调 ±0.1 秒（Shift ±1 秒）
  - 设好后默认循环播放这一段；可拖时间轴细调
  - 点「保存起止点」写入 pwa/clips.json
  - 点「导出片段」用 ffmpeg 生成 pwa/clips/<编号>.mp4（720p，体积小）和同名 .jpg 封面

依赖：Python 3.9+；导出片段需要本机装有 ffmpeg / ffprobe。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

PWA_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = PWA_DIR.parent
# 本地直接运行时写回 pwa/；容器部署时由环境变量指向 DockerData 挂载目录。
CLIPS_JSON = Path(os.environ.get('CLIPS_JSON') or (PWA_DIR / 'clips.json')).expanduser()
CLIPS_DIR = Path(os.environ.get('CLIPS_DIR') or (PWA_DIR / 'clips')).expanduser()
VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.webm', '.mkv'}
FFMPEG = 'ffmpeg'

STATE = {'videos': [], 'dir': None, 'clips': {}, 'port': 8150}


def load_clips():
    if CLIPS_JSON.exists():
        try:
            return json.loads(CLIPS_JSON.read_text(encoding='utf-8'))
        except Exception:
            return {}
    return {}


def save_clips(data):
    CLIPS_JSON.parent.mkdir(parents=True, exist_ok=True)
    tmp = CLIPS_JSON.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(CLIPS_JSON)


def display_path(path):
    try:
        return str(path.relative_to(PROJECT_DIR))
    except ValueError:
        return str(path)


# 原视频文件夹名 → PWA 章节号（与 build_data.py 的 FOLDER_TO_CH 保持一致）
FOLDER_TO_CH = {
    1: 1,   # 1.Ben Johns 匹克球基础
    2: 2,   # 2.Ben Johns 匹克球进攻o
    6: 3,   # 6.Ben Johns&Collin Johns匹克球重置o
    3: 4,   # 3.匹克球反击o
    5: 5,   # 5.匹克球丁克o
    7: 6,   # 7.匹克球假动作o
    4: 7,   # 4.匹克球抽球o
}


def guess_code(name, parent=''):
    # 直接带 1-1 形式的文件名（只认开头，避免把「15发球基础2.0」里的 2.0 当编号）
    # 排除「2.3.5-4.0级别抽球」这类小数序列，避免把 2.3 误认成 2-3；
    # 这类文件会走下面的文件夹章节 + 开头数字兜底（如 4.匹克球抽球o → 7-2）。
    m = re.match(r'^\s*(\d{1,2})\s*[-_．.．]\s*(\d{1,2})(?!\s*[.．]\s*\d)(?:[^0-9]|$)', name)
    if m:
        return f'{int(m.group(1))}-{int(m.group(2))}'
    # 「13双跳规则」这种：章节来自所在文件夹前缀，编号来自文件名开头数字
    n = re.match(r'^\s*(\d{1,3})(?:\D|$)', name)
    if not n:
        return ''
    f = re.match(r'^(\d{1,2})[.\s、_-]', parent)
    if f:
        fno = int(f.group(1))
        ch = FOLDER_TO_CH.get(fno, fno)
    else:
        ch = 0
    return f'{ch}-{int(n.group(1))}' if ch else ''


def scan_videos(video_dir):
    p = Path(video_dir).expanduser().resolve()
    if not p.is_dir():
        sys.exit(f'视频目录不存在：{p}')
    files = []
    for f in sorted(p.rglob('*')):
        # 跳过隐藏文件/目录（含 macOS 外置盘上的 AppleDouble「._*」文件；
        # 某些外置盘在 Docker bind mount 下直接 stat 这些文件会返回 EPERM）。
        if f.name.startswith('.'):
            continue
        try:
            if not f.is_file():
                continue
        except OSError:
            continue
        if f.suffix.lower() in VIDEO_EXT:
            files.append(f)
    # 优先按编号排序，其次文件名
    def key(f):
        code = guess_code(f.stem, f.parent.name)
        if code:
            a, b = code.split('-')
            return (0, int(a), int(b), f.name)
        return (1, 0, 0, f.name)
    files.sort(key=key)
    STATE['dir'] = str(p)
    STATE['videos'] = files


def probe_duration(path):
    try:
        out = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', str(path)],
            capture_output=True, text=True, timeout=20)
        return round(float(out.stdout.strip()), 2)
    except Exception:
        return None


def normalize_segments(payload):
    """兼容旧版 {start,end}，新版支持 {segments:[{start,end}, ...]}。"""
    raw = payload.get('segments')
    if not isinstance(raw, list) or not raw:
        raw = [{'start': payload.get('start'), 'end': payload.get('end')}]
    segs = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError('片段格式不正确')
        start = float(item.get('start') or 0)
        end = float(item.get('end') or 0)
        if start < 0 or end <= start:
            raise ValueError('每段都要满足：止点大于起点，且起点不小于 0')
        segs.append({'start': round(start, 2), 'end': round(end, 2)})
    if not segs:
        raise ValueError('至少需要一段')
    return segs


def probe_has_audio(path):
    try:
        out = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'a',
             '-show_entries', 'stream=index', '-of', 'csv=p=0', str(path)],
            capture_output=True, text=True, timeout=20)
        return bool(out.stdout.strip())
    except Exception:
        return False


def export_clip(code, video_path, segments):
    """把同一原视频的 1 个或多个起止段按顺序拼接导出为一个 mp4。"""
    if not segments:
        raise ValueError('至少需要一段')
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    code_safe = re.sub(r'[^0-9A-Za-z_-]', '_', code or 'clip')
    out = CLIPS_DIR / f'{code_safe}.mp4'
    poster = CLIPS_DIR / f'{code_safe}.jpg'
    total_dur = sum(max(0.2, s['end'] - s['start']) for s in segments)

    if len(segments) == 1:
        seg = segments[0]
        start, dur = seg['start'], max(0.2, seg['end'] - seg['start'])
        cmd = [
            FFMPEG, '-y', '-hide_banner', '-loglevel', 'error',
            '-ss', f'{start:.3f}', '-i', str(video_path), '-t', f'{dur:.3f}',
            '-vf', "scale=-2:'min(720,ih)'", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28',
            '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', str(out),
        ]
    else:
        has_audio = probe_has_audio(video_path)
        cmd = [FFMPEG, '-y', '-hide_banner', '-loglevel', 'error']
        for seg in segments:
            dur = max(0.2, seg['end'] - seg['start'])
            cmd += ['-ss', f"{seg['start']:.3f}", '-t', f'{dur:.3f}', '-i', str(video_path)]
        fc = []
        for i in range(len(segments)):
            # 源视频可能没有音轨；有音轨时视频+音频一起 concat，保证口型和声音对齐
            fc.append(f'[{i}:v]scale=-2:min(720\\,ih),setpts=PTS-STARTPTS[v{i}]')
            if has_audio:
                fc.append(f'[{i}:a]asetpts=PTS-STARTPTS[a{i}]')
        if has_audio:
            fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(segments))) +
                      f"concat=n={len(segments)}:v=1:a=1[v][a]")
        else:
            fc.append(''.join(f'[v{i}]' for i in range(len(segments))) +
                      f"concat=n={len(segments)}:v=1:a=0[v]")
        cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]']
        if has_audio:
            cmd += ['-map', '[a]', '-c:a', 'aac', '-b:a', '96k']
        cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-movflags', '+faststart', str(out)]

    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-400:] or 'ffmpeg 失败')
    s0 = segments[0]
    mid = s0['start'] + max(0.2, s0['end'] - s0['start']) / 2
    subprocess.run(
        [FFMPEG, '-y', '-hide_banner', '-loglevel', 'error',
         '-ss', f'{mid:.3f}', '-i', str(video_path), '-frames:v', '1',
         '-vf', "scale=-2:720", '-q:v', '4', str(poster)],
        capture_output=True, text=True, timeout=60)
    return {
        'file': display_path(out),
        'poster': display_path(poster) if poster.exists() else '',
        'size': out.stat().st_size if out.exists() else 0,
        'duration': round(total_dur, 2),
        'segments': len(segments),
    }


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>匹克球教程 · 精华片段选段工具</title>
<style>
  :root { --bg:#F5F7FB; --card:#fff; --line:#D8DEE8; --text:#1B2420; --muted:#6C7F77; --accent:#0E7C5A; --accent-weak:#E3F2EC; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; }
  header { display:flex; align-items:center; gap:12px; padding:10px 16px; background:#fff; border-bottom:1px solid var(--line); }
  header h1 { margin:0; font-size:16px; }
  header .dir { color:var(--muted); font-size:12px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .wrap { display:flex; height:calc(100vh - 47px); }
  aside { width:260px; flex:none; border-right:1px solid var(--line); background:#fff; overflow:auto; }
  aside .item { padding:8px 12px; cursor:pointer; border-bottom:1px solid #F0F3F6; display:flex; gap:8px; align-items:center; }
  aside .item:hover { background:#F3F8F6; }
  aside .item.sel { background:var(--accent-weak); }
  aside .item .c { flex:none; min-width:40px; height:24px; padding:0 6px; border-radius:6px; background:var(--accent-weak); color:var(--accent); font-weight:700; font-size:12px; display:inline-flex; align-items:center; justify-content:center; }
  aside .item .n { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:13px; }
  aside .item .ok { color:var(--accent); font-size:12px; }
  main { flex:1; min-width:0; overflow:auto; padding:16px; display:flex; flex-direction:column; gap:12px; }
  .playerbox { background:#000; border-radius:10px; overflow:hidden; display:flex; justify-content:center; max-height:52vh; }
  video { max-width:100%; max-height:52vh; display:block; outline:none; }
  .bar { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; display:flex; flex-direction:column; gap:10px; }
  .row { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
  .time { font-variant-numeric:tabular-nums; font-weight:700; font-size:15px; }
  .time .muted { color:var(--muted); font-weight:400; font-size:12px; }
  button { font:inherit; cursor:pointer; border-radius:8px; padding:7px 12px; border:1px solid var(--line); background:#fff; color:var(--text); }
  button:hover { background:#F3F8F6; }
  button.primary { background:var(--accent); border-color:var(--accent); color:#fff; font-weight:600; }
  button.primary:hover { background:#0B6A4D; }
  button.on { background:var(--accent-weak); border-color:var(--accent); color:var(--accent); font-weight:600; }
  button.danger { color:#A12C2C; border-color:#E7C4C4; }
  button.danger:hover { background:#FFF2F2; }
  button:disabled { opacity:.45; cursor:default; }
  label { color:var(--muted); font-size:13px; display:inline-flex; align-items:center; gap:6px; }
  input[type=number], input[type=text] { height:32px; border:1px solid var(--line); border-radius:8px; padding:0 8px; font:inherit; width:110px; }
  input[type=text] { width:90px; }
  .hint { color:var(--muted); font-size:12px; }
  .status { font-size:13px; color:var(--accent); min-height:20px; }
  .status.err { color:#B3261E; }
  kbd { background:#EEF1F5; border:1px solid #D8DEE8; border-radius:4px; padding:0 5px; font-size:12px; font-family:inherit; }
  .segbox { border:1px dashed var(--line); border-radius:10px; padding:8px 10px; display:flex; flex-direction:column; gap:8px; background:#FAFCFB; }
  .seglist { display:flex; flex-direction:column; gap:6px; }
  .segrow { display:flex; align-items:center; gap:8px; padding:6px 8px; border:1px solid var(--line); border-radius:8px; background:#fff; }
  .segrow.active { border-color:var(--accent); background:var(--accent-weak); }
  .segrow .segpick { border:0; background:transparent; padding:3px 6px; font-weight:700; color:var(--accent); }
  .segrow .seginfo { flex:1; font-size:13px; font-variant-numeric:tabular-nums; }
  .segrow .segdel { padding:4px 8px; font-size:12px; }
</style>
</head>
<body>
<header>
  <h1>匹克球教程 · 精华片段选段</h1>
  <div class="dir" id="dir"></div>
</header>
<div class="wrap">
  <aside id="list"></aside>
  <main>
    <div class="playerbox"><video id="v" controls preload="metadata"></video></div>
    <div class="bar">
      <div class="segbox">
        <div class="row">
          <strong style="font-size:13px">片段列表（可多段）</strong>
          <button id="btnAddSeg" type="button">+ 新增一段（当前时间为起点）</button>
          <span class="hint">多段按列表顺序拼成一个预览视频</span>
        </div>
        <div class="seglist" id="segList"></div>
      </div>
      <div class="row">
        <div class="time"><span id="cur">0:00.0</span> <span class="muted">/ <span id="dur">0:00</span></span></div>
        <button id="btnPlay">播放 / 暂停 <kbd>空格</kbd></button>
        <button id="btnLoop" class="on">循环这一小段：开</button>
        <button id="btnRew">« 后退 2 秒</button>
        <button id="btnFwd">前进 2 秒 »</button>
      </div>
      <div class="row">
        <button id="btnIn" class="primary">设起点 <kbd>I</kbd></button>
        <button id="btnOut" class="primary">设止点 <kbd>O</kbd></button>
        <label>起点(秒) <input type="number" id="inpStart" step="0.1" min="0"></label>
        <label>止点(秒) <input type="number" id="inpEnd" step="0.1" min="0"></label>
        <label>编号 <input type="text" id="inpCode" placeholder="1-1"></label>
        <span class="hint" id="clipLen"></span>
      </div>
      <div class="row">
        <button id="btnTry">试听拼接（全部段）</button>
        <button id="btnSave" class="primary">保存片段</button>
        <button id="btnExport">导出拼接片段（mp4）</button>
        <button id="btnClear" class="danger">清除这条</button>
        <span class="hint">←/→ 微调 0.1 秒（按住 Shift 1 秒）· 上下条 <kbd>N</kbd> <kbd>P</kbd></span>
      </div>
      <div class="status" id="status"></div>
    </div>
  </main>
</div>
<script>
(function () {
  var videos = [], clips = {}, sel = -1;
  var $ = function (id) { return document.getElementById(id); };
  var v = $('v');
  var loopSeg = true;
  var segs = [{ start: 0, end: 0 }];
  var active = 0;
  var previewing = false, previewIdx = 0;

  function fmt(t) {
    if (!isFinite(t)) return '0:00.0';
    var m = Math.floor(t / 60), s = t - m * 60;
    return m + ':' + (s < 10 ? '0' : '') + s.toFixed(1);
  }
  function round1(t) { return Math.round((Number(t) || 0) * 10) / 10; }
  function segDur(s) { return Math.max(0, (Number(s.end) || 0) - (Number(s.start) || 0)); }
  function validSegs() {
    return segs.filter(function (s) { return segDur(s) > 0; });
  }
  function totalDur() {
    var sum = 0;
    for (var i = 0; i < segs.length; i++) sum += segDur(segs[i]);
    return sum;
  }
  function st(msg, err) { var el = $('status'); el.textContent = msg || ''; el.className = 'status' + (err ? ' err' : ''); }
  function ensureSeg() {
    if (!segs.length) segs = [{ start: 0, end: 0 }];
    if (active < 0 || active >= segs.length) active = 0;
  }
  function syncInputs() {
    ensureSeg();
    var cur = segs[active];
    var has = (Number(cur.start) > 0) || (Number(cur.end) > 0);
    $('inpStart').value = has ? cur.start : '';
    $('inpEnd').value = Number(cur.end) > 0 ? cur.end : '';
  }
  function renderSegs() {
    var html = '';
    for (var i = 0; i < segs.length; i++) {
      var sg = segs[i], d = segDur(sg);
      var txt = (Number(sg.start) || Number(sg.end))
        ? (fmt(sg.start) + ' → ' + fmt(sg.end) + ' · ' + d.toFixed(1) + ' 秒')
        : '未设置起止点';
      html += '<div class="segrow' + (i === active ? ' active' : '') + '" data-i="' + i + '">' +
        '<button type="button" class="segpick" data-i="' + i + '">第 ' + (i + 1) + ' 段</button>' +
        '<span class="seginfo">' + txt + '</span>' +
        (segs.length > 1 ? '<button type="button" class="segdel danger" data-i="' + i + '">删除</button>' : '') +
        '</div>';
    }
    $('segList').innerHTML = html;
  }
  function refreshButtons() {
    ensureSeg();
    $('btnLoop').textContent = '循环：' + (loopSeg ? '开' : '关');
    $('btnLoop').className = loopSeg ? 'on' : '';
    var cur = segs[active], d = segDur(cur);
    var all = validSegs(), total = totalDur();
    $('btnTry').textContent = all.length > 1 ? ('试听拼接（' + all.length + ' 段）') : '试听这一小段';
    $('clipLen').textContent = d
      ? ('当前段 ' + d.toFixed(1) + ' 秒' + (segs.length > 1 ? ' · 共 ' + segs.length + ' 段 ' + total.toFixed(1) + ' 秒' : ''))
      : (segs.length > 1 && total > 0 ? ('已设 ' + all.length + ' 段 · 合计 ' + total.toFixed(1) + ' 秒') : '');
  }

  function loadList() {
    fetch('/api/videos').then(function (r) { return r.json(); }).then(function (d) {
      videos = d.videos; clips = d.clips || {};
      $('dir').textContent = d.dir + '（' + videos.length + ' 个视频）';
      renderList();
      if (videos.length && sel < 0) select(0);
    });
  }
  function renderList() {
    var html = '';
    for (var i = 0; i < videos.length; i++) {
      var it = videos[i];
      var saved = it.code && clips[it.code];
      var nseg = saved && saved.segments && saved.segments.length ? saved.segments.length : 1;
      var badge = saved ? (saved.exported ? '已导出' : ('已存' + (nseg > 1 ? '·' + nseg + '段' : ''))) : '';
      html += '<div class="item' + (i === sel ? ' sel' : '') + '" data-i="' + i + '">' +
        '<span class="c">' + (it.code || '?') + '</span>' +
        '<span class="n">' + it.name + '</span>' +
        (badge ? '<span class="ok">' + badge + '</span>' : '') +
        '</div>';
    }
    $('list').innerHTML = html;
  }
  function select(i) {
    sel = i;
    previewing = false;
    var it = videos[i];
    v.src = '/api/file/' + i;
    v.load();
    $('inpCode').value = it.code || '';
    var saved = clips[it.code];
    if (saved && Array.isArray(saved.segments) && saved.segments.length) {
      segs = saved.segments.map(function (s) { return { start: Number(s.start) || 0, end: Number(s.end) || 0 }; });
    } else if (saved && Number(saved.end) > Number(saved.start)) {
      segs = [{ start: Number(saved.start) || 0, end: Number(saved.end) || 0 }];
    } else {
      segs = [{ start: 0, end: 0 }];
    }
    active = 0;
    syncInputs(); refreshButtons(); renderSegs(); renderList(); st('');
  }

  v.addEventListener('loadedmetadata', function () {
    $('dur').textContent = fmt(v.duration);
  });
  var lastT = 0, userSeeking = false;
  v.addEventListener('seeking', function () { userSeeking = true; });
  v.addEventListener('seeked', function () { lastT = v.currentTime; userSeeking = false; });
  v.addEventListener('timeupdate', function () {
    var t = v.currentTime;
    $('cur').textContent = fmt(t);
    /* 试听拼接：按列表顺序逐段播放，两段之间自动跳过中间不需要的内容 */
    if (previewing) {
      var list = validSegs();
      if (!list.length) { previewing = false; lastT = t; return; }
      if (previewIdx >= list.length) previewIdx = 0;
      var cur = list[previewIdx];
      if (loopSeg && !userSeeking && !v.seeking && !v.paused &&
          lastT < cur.end && t >= cur.end - 0.02 && t < cur.end + 0.8) {
        if (previewIdx < list.length - 1) {
          previewIdx++;
          v.currentTime = list[previewIdx].start;
          lastT = list[previewIdx].start;
          return;
        } else if (loopSeg) {
          previewIdx = 0;
          v.currentTime = list[0].start;
          lastT = list[0].start;
          return;
        } else {
          v.pause(); previewing = false;
        }
      }
    } else {
      /* 普通循环：循环当前正在编辑的这一段 */
      ensureSeg();
      var curSeg = segs[active];
      if (loopSeg && curSeg && curSeg.end > curSeg.start && !userSeeking && !v.seeking && !v.paused &&
          lastT < curSeg.end && t >= curSeg.end - 0.02 && t < curSeg.end + 0.8) {
        v.currentTime = curSeg.start;
        lastT = curSeg.start;
        return;
      }
    }
    lastT = t;
  });

  function togglePlay() {
    if (v.paused) {
      var p = v.play();
      if (p && p.catch) p.catch(function (err) {
        st('播放失败：' + ((err && err.message) || err), true);
      });
    } else {
      v.pause();
    }
  }
  $('btnPlay').onclick = togglePlay;
  $('btnLoop').onclick = function () { loopSeg = !loopSeg; refreshButtons(); };
  $('btnRew').onclick = function () { v.currentTime = Math.max(0, v.currentTime - 2); };
  $('btnFwd').onclick = function () { v.currentTime = Math.min(v.duration || 1e9, v.currentTime + 2); };
  $('btnIn').onclick = function () {
    ensureSeg();
    var cur = segs[active];
    cur.start = round1(v.currentTime);
    if (cur.end && cur.end <= cur.start) cur.end = 0;
    if (!cur.end) $('inpEnd').value = '';
    $('inpStart').value = cur.start;
    previewing = false;
    refreshButtons(); renderSegs(); st('第 ' + (active + 1) + ' 段起点设为 ' + fmt(cur.start));
  };
  $('btnOut').onclick = function () {
    ensureSeg();
    var cur = segs[active];
    cur.end = round1(v.currentTime);
    if (!cur.start && v.currentTime > 1) { cur.start = 0; $('inpStart').value = 0; }
    $('inpEnd').value = cur.end;
    previewing = false;
    refreshButtons(); renderSegs();
    st('第 ' + (active + 1) + ' 段止点设为 ' + fmt(cur.end) + '，本段 ' + Math.max(0, cur.end - cur.start).toFixed(1) + ' 秒');
  };
  $('btnAddSeg').onclick = function () {
    readInputs();
    previewing = false;
    var t = round1(v.currentTime);
    segs.push({ start: t, end: 0 });
    active = segs.length - 1;
    $('inpStart').value = t; $('inpEnd').value = '';
    refreshButtons(); renderSegs();
    st('已新增第 ' + (active + 1) + ' 段，起点 ' + fmt(t) + '；把视频拖到结束位置后按 O 设止点');
  };
  $('btnTry').onclick = function () {
    readInputs();
    var list = validSegs();
    if (!list.length) { st('请先设起点和止点', true); return; }
    previewing = true; previewIdx = 0;
    userSeeking = true;
    v.currentTime = list[0].start;
    lastT = list[0].start;
    loopSeg = true; refreshButtons();
    v.play().catch(function () {});
  };
  $('inpStart').addEventListener('change', readInputs);
  $('inpEnd').addEventListener('change', readInputs);
  function readInputs() {
    ensureSeg();
    var cur = segs[active];
    cur.start = Number($('inpStart').value) || 0;
    cur.end = Number($('inpEnd').value) || 0;
    previewing = false;
    refreshButtons(); renderSegs();
  }
  function payload() {
    readInputs();
    return {
      code: $('inpCode').value.trim(),
      file: sel >= 0 ? videos[sel].path : '',
      segments: segs.map(function (s) { return { start: Number(s.start) || 0, end: Number(s.end) || 0 }; })
    };
  }
  function checkPayload(p) {
    if (!p.code) return '请填编号，如 1-1';
    if (!p.segments.length) return '请至少设置一段';
    for (var i = 0; i < p.segments.length; i++) {
      if (p.segments[i].end <= p.segments[i].start) return '第 ' + (i + 1) + ' 段止点要大于起点';
    }
    return '';
  }
  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.error) throw new Error(j.error || r.status); return j; }); });
  }
  $('btnSave').onclick = function () {
    var p = payload();
    var err = checkPayload(p); if (err) { st(err, true); return; }
    post('/api/save', p).then(function () {
      var total = 0; p.segments.forEach(function (s) { total += s.end - s.start; });
      st('已保存 ' + p.code + '：' + p.segments.length + ' 段，合计 ' + total.toFixed(1) + ' 秒');
      return reloadClips();
    }).catch(function (e) { st(e.message, true); });
  };
  $('btnExport').onclick = function () {
    var p = payload();
    var err = checkPayload(p); if (err) { st(err, true); return; }
    st('正在导出 ' + p.code + '（' + p.segments.length + ' 段拼接）…');
    post('/api/export', p).then(function (j) {
      st('已导出 ' + j.file + '（' + (j.size / 1048576).toFixed(2) + 'MB，' + j.duration + ' 秒，' + j.segments + ' 段）');
      return reloadClips();
    }).catch(function (e) { st('导出失败：' + e.message, true); });
  };
  $('btnClear').onclick = function () {
    var code = $('inpCode').value.trim();
    if (!code) { st('这条没有编号，无法清除', true); return; }
    post('/api/clear', { code: code }).then(function (j) {
      if (!j.removed) { st('编号 ' + code + ' 没有保存记录', true); return; }
      previewing = false; segs = [{ start: 0, end: 0 }]; active = 0;
      syncInputs(); refreshButtons(); renderSegs();
      st('已清除 ' + code + ' 的保存记录' + (j.files && j.files.length ? '（含导出文件）' : ''));
      return reloadClips();
    }).catch(function (e) { st('清除失败：' + e.message, true); });
  };
  function reloadClips() {
    return fetch('/api/videos').then(function (r) { return r.json(); }).then(function (d) {
      clips = d.clips || {}; renderList();
    });
  }

  $('list').addEventListener('click', function (e) {
    var it = e.target.closest('.item'); if (!it) return;
    select(Number(it.getAttribute('data-i')));
  });
  $('segList').addEventListener('click', function (e) {
    var del = e.target.closest('.segdel');
    if (del) {
      var di = Number(del.getAttribute('data-i'));
      if (segs.length <= 1) return;
      segs.splice(di, 1);
      if (active >= segs.length) active = segs.length - 1;
      if (active > di) active--;
      previewing = false;
      syncInputs(); refreshButtons(); renderSegs();
      st('已删除第 ' + (di + 1) + ' 段');
      return;
    }
    var row = e.target.closest('.segrow');
    if (!row) return;
    active = Number(row.getAttribute('data-i'));
    previewing = false;
    syncInputs(); refreshButtons(); renderSegs();
    if (segs[active] && segs[active].start > 0) v.currentTime = segs[active].start;
  });
  document.addEventListener('keydown', function (e) {
    /* 输入法正在组词时让输入法处理空格/候选；其余情况空格一律作为播放/暂停。
       使用捕获阶段 + preventDefault/stopPropagation，避免焦点在视频、按钮或
       起点/止点输入框时触发原生控件或焦点按钮的第二次点击。 */
    if (e.isComposing || e.keyCode === 229) return;
    var t = e.target || {};
    var tag = (t.tagName || '').toUpperCase();
    var editable = /INPUT|TEXTAREA|SELECT/.test(tag) || t.isContentEditable;
    var k = (e.key || '').toLowerCase();
    if (e.code === 'Space' || k === ' ' || k === 'space' || k === 'spacebar') {
      e.preventDefault();
      e.stopPropagation();
      if (!e.repeat) togglePlay();
      return;
    }
    if (editable) return;
    if (k === 'i') $('btnIn').click();
    else if (k === 'o') $('btnOut').click();
    else if (k === 'arrowleft') { e.preventDefault(); v.currentTime = Math.max(0, v.currentTime - (e.shiftKey ? 1 : 0.1)); }
    else if (k === 'arrowright') { e.preventDefault(); v.currentTime = v.currentTime + (e.shiftKey ? 1 : 0.1); }
    else if (k === 'n' && sel < videos.length - 1) select(sel + 1);
    else if (k === 'p' && sel > 0) select(sel - 1);
  }, true);

  loadList();
})();
</script>
</body>
</html>
'''


class Handler(BaseHTTPRequestHandler):
    server_version = 'ClipTool/1.0'

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(n) if n else b'{}'
        return json.loads(raw.decode('utf-8') or '{}')

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/index.html'):
            body = HTML.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if u.path == '/api/health':
            self._json({'ok': True, 'service': 'p084-clip-tool', 'videos': len(STATE['videos'])})
            return
        if u.path == '/api/videos':
            vids = []
            for i, f in enumerate(STATE['videos']):
                vids.append({'i': i, 'name': f.name, 'path': str(f), 'code': guess_code(f.stem, f.parent.name)})
            self._json({'dir': STATE['dir'], 'videos': vids, 'clips': load_clips()})
            return
        m = re.match(r'^/api/file/(\d+)$', u.path)
        if m:
            i = int(m.group(1))
            if 0 <= i < len(STATE['videos']):
                self._serve_video(STATE['videos'][i])
            else:
                self._json({'error': 'no such file'}, 404)
            return
        self._json({'error': 'not found'}, 404)

    def _serve_video(self, path):
        try:
            size = path.stat().st_size
            start, end = 0, size - 1
            rng = self.headers.get('Range')
            status = 200
            if rng:
                m = re.match(r'bytes=(\d*)-(\d*)', rng)
                if m:
                    if m.group(1):
                        start = int(m.group(1))
                        if m.group(2):
                            end = min(int(m.group(2)), size - 1)
                    elif m.group(2):
                        start = max(0, size - int(m.group(2)))
                    status = 206
            length = max(0, end - start + 1)
            self.send_response(status)
            self.send_header('Content-Type', 'video/mp4')
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(length))
            if status == 206:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if self.command == 'HEAD':
                return
            with path.open('rb') as f:
                f.seek(start)
                remain = length
                while remain > 0:
                    chunk = f.read(min(256 * 1024, remain))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remain -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self):
        m = re.match(r'^/api/file/(\d+)$', urlparse(self.path).path)
        if m:
            i = int(m.group(1))
            if 0 <= i < len(STATE['videos']):
                self._serve_video(STATE['videos'][i])
            else:
                self._json({'error': 'no such file'}, 404)
            return
        self._json({'error': 'not found'}, 404)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == '/api/save':
            try:
                p = self._read_json()
                code = str(p.get('code') or '').strip()
                if not code:
                    return self._json({'error': '编号不能为空'}, 400)
                segments = normalize_segments(p)
                clips = load_clips()
                old = clips.get(code, {})
                old_segs = old.get('segments') if isinstance(old.get('segments'), list) and old.get('segments') else (
                    [{'start': old.get('start', 0), 'end': old.get('end', 0)}] if old else [])
                same = (old.get('file') == p.get('file', '') and
                        [(round(float(x.get('start', 0)), 2), round(float(x.get('end', 0)), 2)) for x in old_segs] ==
                        [(x['start'], x['end']) for x in segments])
                rec = {
                    'code': code, 'file': p.get('file', ''), 'segments': segments,
                    'start': segments[0]['start'], 'end': segments[0]['end'],
                    'exported': bool(same and old.get('exported', False)),
                    'updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                }
                if rec['exported'] and old.get('clip'):
                    rec['clip'] = old.get('clip')
                    rec['poster'] = old.get('poster', '')
                    rec['size'] = old.get('size', 0)
                clips[code] = rec
                save_clips(clips)
                return self._json({'ok': True, 'segments': segments})
            except Exception as e:
                return self._json({'error': str(e)}, 500)
        if u.path == '/api/export':
            try:
                p = self._read_json()
                code = str(p.get('code') or '').strip()
                src = Path(str(p.get('file') or ''))
                if not code or not src.is_file():
                    return self._json({'error': '参数不完整（编号 / 源文件）'}, 400)
                segments = normalize_segments(p)
                info = export_clip(code, src, segments)
                clips = load_clips()
                clips[code] = {
                    'code': code, 'file': str(src), 'segments': segments,
                    'start': segments[0]['start'], 'end': segments[0]['end'],
                    'exported': True, 'clip': info['file'], 'poster': info['poster'],
                    'size': info['size'], 'duration': info.get('duration', 0),
                    'updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                }
                save_clips(clips)
                return self._json({'ok': True, **info})
            except Exception as e:
                return self._json({'error': str(e)}, 500)
        if u.path == '/api/clear':
            try:
                p = self._read_json()
                code = str(p.get('code') or '').strip()
                if not code:
                    return self._json({'error': '编号不能为空'}, 400)
                clips = load_clips()
                if code not in clips:
                    return self._json({'ok': True, 'removed': False, 'files': []})
                clips.pop(code, None)
                save_clips(clips)
                code_safe = re.sub(r'[^0-9A-Za-z_-]', '_', code)
                removed_files = []
                for suffix in ('.mp4', '.jpg'):
                    fp = CLIPS_DIR / f'{code_safe}{suffix}'
                    if fp.exists():
                        fp.unlink()
                        removed_files.append(str(fp))
                return self._json({'ok': True, 'removed': True, 'files': removed_files})
            except Exception as e:
                return self._json({'error': str(e)}, 500)
        self._json({'error': 'not found'}, 404)


def main():
    ap = argparse.ArgumentParser(description='匹克球教程 PWA 精华片段选段工具')
    ap.add_argument('--videos', default=os.environ.get('CLIP_TOOL_VIDEOS'), help='原视频所在目录（或环境变量 CLIP_TOOL_VIDEOS）')
    ap.add_argument('--host', default=os.environ.get('CLIP_TOOL_HOST', '127.0.0.1'), help='监听地址，默认 127.0.0.1')
    ap.add_argument('--port', type=int, default=int(os.environ.get('CLIP_TOOL_PORT', '8150')))
    args = ap.parse_args()
    if not args.videos:
        ap.error('需要 --videos 或环境变量 CLIP_TOOL_VIDEOS')
    scan_videos(args.videos)
    STATE['port'] = args.port
    print(f'视频目录：{STATE["dir"]}（{len(STATE["videos"])} 个视频）')
    print(f'监听：{args.host}:{args.port}')
    if args.host in ('127.0.0.1', '0.0.0.0'):
        print(f'打开：http://127.0.0.1:{args.port}')
    print('Ctrl+C 退出')
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == '__main__':
    main()