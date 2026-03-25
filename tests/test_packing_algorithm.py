"""
对应 Java 版 PackingAlgorithmTest，增加排样结果可视化输出。
支持两种绘图后端：
  1. matplotlib（如果可用）
  2. 纯标准库 PNG 生成（无需任何第三方依赖）
"""
import os
import sys
import time
import struct
import zlib

# 将项目根目录加入 sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from entity.sky_line_material import SkyLineMaterial
from entity.sky_line_part import SkyLinePart
from entity.sky_line_placed_part import SkyLinePlacedPart
from algorithm.packing_algorithm import PackingAlgorithm
from utils.txt_util import read

# 尝试导入 matplotlib
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    import matplotlib.colors as mcolors
    _HAS_MATPLOTLIB = True
except Exception:
    _HAS_MATPLOTLIB = False

# ---------------------------------------------------------------------------
# 颜色表
# ---------------------------------------------------------------------------
_PALETTE_RGB = [
    (0x4E,0x79,0xA7),(0xF2,0x8E,0x2B),(0xE1,0x57,0x59),(0x76,0xB7,0xB2),
    (0x59,0xA1,0x4F),(0xED,0xC9,0x48),(0xB0,0x7A,0xA1),(0xFF,0x9D,0xA7),
    (0x9C,0x75,0x5F),(0x00,0xBC,0xD4),(0x8B,0xC3,0x4A),(0xFF,0x57,0x22),
    (0x9C,0x27,0xB0),(0x3F,0x51,0xB5),(0x00,0x96,0x88),(0xCD,0xDC,0x39),
    (0xFF,0xC1,0x07),(0xE9,0x1E,0x63),(0x60,0x7D,0x8B),(0xBA,0xB0,0xAC),
]
_PALETTE_HEX = ["#{:02X}{:02X}{:02X}".format(*c) for c in _PALETTE_RGB]


# ===========================================================================
# 后端一：matplotlib
# ===========================================================================
def _draw_matplotlib(sky_line_material, placed_parts, output_path, title):
    mat_w = sky_line_material.width
    mat_h = sky_line_material.height
    max_inch = 10
    fig_w = max_inch if mat_w >= mat_h else max_inch * mat_w / mat_h
    fig_h = (max_inch * mat_h / mat_w + 1.2) if mat_w >= mat_h else max_inch

    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("#1E1E2E")
    ax.set_facecolor("#2A2A3E")

    ax.add_patch(patches.FancyBboxPatch(
        (0,0), mat_w, mat_h, boxstyle="round,pad=2",
        linewidth=2, edgecolor="#A0A0C0", facecolor="#2A2A3E", zorder=0))

    id_to_color = {}
    ci = 0
    for p in placed_parts:
        if p.id not in id_to_color:
            id_to_color[p.id] = _PALETTE_HEX[ci % len(_PALETTE_HEX)]
            ci += 1

    for p in placed_parts:
        color = id_to_color[p.id]
        ax.add_patch(patches.FancyBboxPatch(
            (p.x, p.y), p.width, p.height, boxstyle="round,pad=1",
            linewidth=1.2,
            edgecolor=mcolors.to_rgba(color, alpha=1.0),
            facecolor=mcolors.to_rgba(color, alpha=0.75), zorder=1))
        cx, cy = p.x + p.width/2, p.y + p.height/2
        if p.width > mat_w*0.04 and p.height > mat_h*0.04:
            ax.text(cx, cy+p.height*0.12, p.id, ha="center", va="center",
                    fontsize=max(5,min(9,p.width*0.06)),
                    color="white", fontweight="bold", zorder=2)
            ax.text(cx, cy-p.height*0.18,
                    f"{p.width:.0f}\u00d7{p.height:.0f}",
                    ha="center", va="center",
                    fontsize=max(4,min(7,p.width*0.05)),
                    color="#CCCCDD", zorder=2)
        if p.is_rotate:
            ax.text(p.x+p.width-3, p.y+p.height-3, "R",
                    ha="right", va="top",
                    fontsize=max(4,min(6,p.width*0.04)),
                    color="#FFD700", fontweight="bold", zorder=3)

    ax.set_xlim(-5, mat_w+5)
    ax.set_ylim(-5, mat_h+5)
    ax.set_aspect("equal")
    ax.tick_params(colors="#A0A0C0", labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#505070")
    ax.set_xlabel(f"Width  (0 ~ {mat_w})", color="#A0A0C0", fontsize=9)
    ax.set_ylabel(f"Height  (0 ~ {mat_h})", color="#A0A0C0", fontsize=9)

    total_area = sum(p.width*p.height for p in placed_parts)
    load_rate = total_area / (mat_w * mat_h)
    ax.set_title(
        f"{title}\nBoard: {mat_w:.0f}\u00d7{mat_h:.0f}   "
        f"Parts: {len(placed_parts)}   Utilization: {load_rate:.2%}",
        color="white", fontsize=11, fontweight="bold", pad=10)

    plt.tight_layout()
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.close(fig)


# ===========================================================================
# 后端二：纯标准库 PNG
# ===========================================================================
def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def _write_png(pixels, width: int, height: int, path: str) -> None:
    rows = []
    for row in pixels:
        rb = bytearray()
        for r, g, b in row:
            rb += bytes([r, g, b])
        rows.append(b"\x00" + bytes(rb))
    compressed = zlib.compress(b"".join(rows), 9)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + _png_chunk(b"IHDR", ihdr)
           + _png_chunk(b"IDAT", compressed)
           + _png_chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def _blend(bg, fg, alpha):
    return tuple(int(bg[i]*(1-alpha) + fg[i]*alpha) for i in range(3))


def _draw_pure_python(sky_line_material, placed_parts, output_path, title):
    mat_w = int(sky_line_material.width)
    mat_h = int(sky_line_material.height)
    max_px = 1200
    scale = max_px / max(mat_w, mat_h)
    margin = max(20, int(30 * scale))
    img_w = int(mat_w * scale) + margin * 2
    img_h = int(mat_h * scale) + margin * 2

    bg       = (0x1E, 0x1E, 0x2E)
    board_bg = (0x2A, 0x2A, 0x3E)
    pixels = [[bg] * img_w for _ in range(img_h)]

    def to_px(rx, ry):
        """排样坐标 -> 像素坐标（y 轴翻转，排样原点在左下）"""
        return (margin + int(rx * scale),
                img_h - margin - int(ry * scale) - 1)

    def fill_rect(rx, ry, rw, rh, color, alpha=1.0):
        x0, y1 = to_px(rx, ry)
        x1, y0 = to_px(rx + rw, ry + rh)
        for py in range(max(0, y0), min(img_h, y1 + 1)):
            for px in range(max(0, x0), min(img_w, x1 + 1)):
                pixels[py][px] = _blend(pixels[py][px], color, alpha)

    def border_rect(rx, ry, rw, rh, color, t=2):
        x0, y1 = to_px(rx, ry)
        x1, y0 = to_px(rx + rw, ry + rh)
        for i in range(t):
            for px in range(max(0,x0+i), min(img_w,x1-i+1)):
                if 0 <= y0+i < img_h: pixels[y0+i][px] = color
                if 0 <= y1-i < img_h: pixels[y1-i][px] = color
            for py in range(max(0,y0+i), min(img_h,y1-i+1)):
                if 0 <= x0+i < img_w: pixels[py][x0+i] = color
                if 0 <= x1-i < img_w: pixels[py][x1-i] = color

    # 板材
    fill_rect(0, 0, mat_w, mat_h, board_bg)
    border_rect(0, 0, mat_w, mat_h, (0xA0, 0xA0, 0xC0), t=3)

    # 零件
    id_to_color = {}
    ci = 0
    for p in placed_parts:
        if p.id not in id_to_color:
            id_to_color[p.id] = _PALETTE_RGB[ci % len(_PALETTE_RGB)]
            ci += 1
    for p in placed_parts:
        c = id_to_color[p.id]
        fill_rect(p.x, p.y, p.width, p.height, c, alpha=0.65)
        border_rect(p.x, p.y, p.width, p.height, c, t=2)

    _write_png(pixels, img_w, img_h, output_path)


# ===========================================================================
# 统一绘图入口
# ===========================================================================
def draw_packing_result(sky_line_material, placed_parts, output_path,
                        title="Packing Result"):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    if _HAS_MATPLOTLIB:
        _draw_matplotlib(sky_line_material, placed_parts, output_path, title)
        print(f"[matplotlib] 排样图已保存：{output_path}")
    else:
        _draw_pure_python(sky_line_material, placed_parts, output_path, title)
        print(f"[pure-python PNG] 排样图已保存：{output_path}")


# ===========================================================================
# 测试入口
# ===========================================================================
def solve_test():
    sky_line_material = SkyLineMaterial(str(0), 400, 400)
    sky_line_part_list = []
    sequence = []

    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "kanghongData.txt")
    data_str = read(data_path, "utf-8")
    for index, line in enumerate(data_str.strip().splitlines()):
        arr = line.strip().split()
        part = SkyLinePart(str(index), float(arr[0]), float(arr[1]), 1, True)
        sky_line_part_list.append(part)
        sequence.append(part.id)

    id_and_part_map     = {p.id: p   for p in sky_line_part_list}
    id_and_part_num_map = {p.id: p.num for p in sky_line_part_list}

    start = time.time()
    solution = PackingAlgorithm().solve_one_order(
        sky_line_material, id_and_part_map, id_and_part_num_map, sequence)

    total_area = sum(p.width * p.height for p in solution.sky_line_placed_part_list)
    solution.load_rate = total_area / sky_line_material.get_area()
    elapsed = (time.time() - start) * 1000

    print(f"\n利用率: {solution.load_rate:.6f}")
    print(f"计算时间: {elapsed:.1f} ms")

    result_dir = os.path.join(os.path.dirname(__file__), "..", "result")
    output_png = os.path.join(result_dir, "packing_result.png")
    draw_packing_result(
        sky_line_material,
        solution.sky_line_placed_part_list,
        output_png,
        title="SkyLine 2D Rectangle Packing",
    )


if __name__ == "__main__":
    solve_test()
