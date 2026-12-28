#!/usr/bin/env python3
"""生成 PWA 图标（纯标准库，无第三方依赖）。用法：python3 pwa/tools/make_icons.py

图案：球场绿渐变底 + 白色球场边线 + 黄色匹克球（带 3 个孔）。
输出：pwa/icons/icon-192.png、icon-512.png、icon-maskable-512.png、apple-touch-icon.png
"""
import math
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "icons"
OUT.mkdir(parents=True, exist_ok=True)

BG_TOP = (22, 163, 122)
BG_BOT = (9, 104, 78)
BALL = (255, 216, 77)
HOLE = (11, 110, 82)
LINE = (255, 255, 255)
SS = 4  # 4x4 超采样抗锯齿


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def smooth(edge0, edge1, x):
    if edge0 == edge1:
        return 1.0 if x >= edge0 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3 - 2 * t)


def render(size, scale=1.0):
    """scale: 图形相对画布的比例（maskable 用 0.78 留安全区）。"""
    buf = bytearray()
    for y in range(size):
        buf.append(0)
        for x in range(size):
            r = g = b = a = 0
            for sy in range(SS):
                for sx in range(SS):
                    u = (x + (sx + 0.5) / SS) / size
                    v = (y + (sy + 0.5) / SS) / size
                    # 背景渐变
                    col = mix(BG_TOP, BG_BOT, (u * 0.35 + v * 0.65))
                    alpha = 1.0
                    # 球场边线（缩放后坐标）
                    cu = 0.5 + (u - 0.5) / scale
                    cv = 0.5 + (v - 0.5) / scale
                    in_canvas = 0 <= cu <= 1 and 0 <= cv <= 1
                    if in_canvas:
                        # 底部两条细白线：底线与厨房线
                        for ly, th in ((0.86, 0.012), (0.985, 0.026)):
                            d = abs(cv - ly)
                            if d < th / 2 + 0.006:
                                k = smooth(th / 2 + 0.006, th / 2 - 0.004, d)
                                col = mix(col, LINE, k * 0.55)
                        # 球
                        bx, by, br = 0.5, 0.50, 0.27
                        dist = math.hypot(cu - bx, cv - by)
                        ball_k = smooth(br + 0.004, br - 0.004, dist)
                        if ball_k > 0:
                            col = mix(col, BALL, ball_k)
                        # 三个孔
                        for hx, hy in ((0.0, -0.105), (-0.115, 0.065), (0.115, 0.065)):
                            hd = math.hypot(cu - (bx + hx), cv - (by + hy))
                            hk = smooth(0.052 + 0.004, 0.052 - 0.004, hd)
                            if hk > 0:
                                col = mix(col, HOLE, hk * ball_k)
                    r += col[0] * alpha
                    g += col[1] * alpha
                    b += col[2] * alpha
                    a += alpha
            n = SS * SS
            buf += bytes((int(round(r / n)), int(round(g / n)), int(round(b / n)), int(round(a / n * 255))))
    return bytes(buf)


def png_bytes(size, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    jobs = [
        ("icon-192.png", 192, 1.0),
        ("icon-512.png", 512, 1.0),
        ("icon-maskable-512.png", 512, 0.78),
        ("apple-touch-icon.png", 180, 1.0),
    ]
    for name, size, scale in jobs:
        raw = render(size, scale)
        (OUT / name).write_bytes(png_bytes(size, raw))
        print("写入", (OUT / name).relative_to(OUT.parent), f"{size}x{size}")


if __name__ == "__main__":
    main()
