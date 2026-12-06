"""Tách sơ đồ hoạt động quá cao thành hai phần hoàn chỉnh để in trong báo cáo.

Mỗi phần giữ hàng tiêu đề đường bơi và đủ bốn cạnh khung; nút bắt đầu của luồng
thứ hai được chuyển nguyên vẹn sang phần 2. Chạy lại sau khi xuất lại PNG từ .drawio:

    python tools/split_activity_diagrams.py
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent.parent / 'graphics' / 'diagrams'
OUT = HERE / 'split'

# Ba đường bơi rộng 470 px: vạch đứng tại x = 0, 469-470, 939-940, 1409-1410.
LANE_INTERIORS = [(2, 469), (471, 939), (941, 1409)]
HEADER = (74, 121)       # vạch trên + hàng tên đường bơi
GAP_ROWS = 24            # khoảng trống thêm trước vạch đáy / sau tiêu đề

SPLITS = {
    # tên ảnh: (dòng bắt đầu vùng chuyển tiếp, dòng kết thúc phần 1, dòng chỉ có vạch làn, vùng giữ nút bắt đầu x0-x1)
    'AD04-Reserve_Parking_and_Charging': (1420, 1460, 2560, (150, 330)),
    'AD05-Redistribute_Vehicles': (995, 1065, 2500, (150, 330)),
}


def flatten(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def erase(img, y0, y1, keep=None):
    """Xóa nội dung trong các làn ở dải dòng [y0, y1), giữ vạch làn và vùng `keep`."""
    for x0, x1 in LANE_INTERIORS:
        spans = [(x0, x1)]
        if keep and x0 <= keep[0] < x1:
            spans = [(x0, keep[0]), (keep[1], x1)]
        for a, b in spans:
            if b > a:
                img.paste((255, 255, 255), (a, y0, b, y1))


def stack(parts, width):
    height = sum(p.height for p in parts)
    out = Image.new('RGB', (width, height), 'white')
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    return out


def split(name, band_top, part1_end, blank_row, keep):
    src = flatten(HERE / f'{name}.png')
    w, h = src.size
    blank = src.crop((0, blank_row, w, blank_row + 1)).resize((w, GAP_ROWS))
    border = src.crop((0, h - 2, w, h))

    top = src.crop((0, 0, w, part1_end))
    # nút bắt đầu của luồng sau thuộc về phần 2
    top.paste((255, 255, 255), (keep[0], band_top, keep[1], part1_end))
    part1 = stack([top, blank, border], w)

    header = src.crop((0, HEADER[0], w, HEADER[1]))
    bottom = src.crop((0, band_top, w, h))
    erase(bottom, 0, part1_end - band_top, keep)
    part2 = stack([header, blank, bottom], w)

    OUT.mkdir(exist_ok=True)
    part1.save(OUT / f'{name}-part1.png', optimize=True)
    part2.save(OUT / f'{name}-part2.png', optimize=True)
    print(name, part1.size, part2.size)


if __name__ == '__main__':
    for n, args in SPLITS.items():
        split(n, *args)
