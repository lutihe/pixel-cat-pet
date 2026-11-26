"""像素猫素材：用字符画描述，运行时按比例绘制到 Canvas 上。"""

WIDTH = 16
HEIGHT = 16

# 每个字符对应一种颜色，"." 表示透明
PALETTE = {
    "K": "#3B2A26",  # 描边
    "O": "#F5A65B",  # 身体
    "P": "#F6A5B8",  # 耳朵内侧 / 鼻子
    "E": "#2E2A28",  # 眼睛
}

# 睁眼的一帧（16 x 16），字母含义见 PALETTE
ROWS = [
    "................",
    "..K..........K..",
    ".KPK........KPK.",
    ".KOK........KOK.",
    ".KOOOOOOOOOOOOK.",
    ".KOOOOOOOOOOOOK.",
    ".KOOEEOOOOEEOOK.",
    ".KOOEEOOOOEEOOK.",
    ".KOOOOOPPOOOOOK.",
    ".KOOOOOOOOOOOOK.",
    "..KOOOOOOOOOOK..",
    ".KOOOOOOOOOOOOK.",
    ".KOOOOOOOOOOOOK.",
    ".KOOOOOOOOOOOOK.",
    ".KOOOKOOOOKOOOK.",
    "..KKKKKKKKKKKK..",
]

# 眨眼时替换掉的两行
BLINK_ROWS = {
    6: ".KOOOOOOOOOOOOK.",
    7: ".KOOKKOOOOKKOOK.",
}


def _rows(blink: bool):
    rows = list(ROWS)
    if blink:
        for index, row in BLINK_ROWS.items():
            rows[index] = row
    return rows


def draw_cat(canvas, left, top, scale, blink=False, facing=1, tag="art"):
    """把像素猫画到 canvas 上。

    left/top: 精灵左上角坐标（屏幕像素）
    scale:   每个像素放大的倍数
    facing:  1 朝右，-1 朝左（水平镜像）
    """
    for row_index, row in enumerate(_rows(blink)):
        if facing < 0:
            row = row[::-1]
        y0 = top + row_index * scale
        # 把连续同色像素合并成一个矩形，减少 Canvas 元素数量
        start = 0
        while start < WIDTH:
            char = row[start]
            end = start
            while end + 1 < WIDTH and row[end + 1] == char:
                end += 1
            color = PALETTE.get(char)
            if color:
                x0 = left + start * scale
                canvas.create_rectangle(
                    x0, y0, x0 + (end - start + 1) * scale, y0 + scale,
                    fill=color, outline=color, tags=tag,
                )
            start = end + 1
