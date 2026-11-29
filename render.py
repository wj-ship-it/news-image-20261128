#!/usr/bin/env python3
"""Render a 1024x1024 newspaper front page for 28 November 2026 world news.

Pure PIL drawing. Run: python3 render.py  -> writes news-frontpage.png
next to this script.
"""

import os
import re

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1024, 1024
MARGIN = 48
CONTENT_W = W - 2 * MARGIN

PAPER = (247, 243, 234)   # warm newsprint
INK = (22, 22, 22)
RULE = (22, 22, 22)
ACCENT = (178, 34, 34)    # brick red for numerals / kickers
MUTED = (90, 86, 78)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CJK_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
CJK_INDEX = 2  # Simplified Chinese face inside the .ttc

MASTHEAD = "THE WORLD FRONT PAGE"
DATE_LINE = "28 November 2026  ·  Saturday"
FOOTER = "THE WORLD FRONT PAGE  ·  28 November 2026  ·  Six stories, verified from multiple sources"

# (headline, summary) — wording verified 2026-11-28, do not embellish.
STORIES = [
    (
        "阿富汗学校爆炸  7 死约百人伤",
        "中学旁存放采矿炸药的仓库爆炸，7 名学生死亡、约 100 人受伤，官员称疑为疏忽所致。",
    ),
    (
        "台湾选举投票日  33 架战机 8 艘军舰绕台",
        "投票日当天，中国 33 架战机、8 艘军舰绕台；北京官媒点名批评执政党台北市长候选人。",
    ),
    (
        "俄称一夜击落 1,246 架乌无人机",
        "俄国防部称创纪录数字，尚未独立核实；乌方称俄发射 162 架，141 架被击落或压制，乌提议黑海停火保粮食出口，俄尚未回应。",
    ),
    (
        "以军空袭加沙 MSF 诊所外  2 人丧生",
        "以军空袭加沙城一处无国界医生诊所外，2 名工作人员丧生，MSF 在加沙殉职人员累计达 17 人。",
    ),
    (
        "欧盟峰会谈崩  预算与援乌贷款推迟",
        "布鲁塞尔 12 小时谈判后，欧盟领导人未就 2028–2034 年长期预算与给乌克兰的 450 亿欧元贷款达成协议，决定推迟到年底再议。",
    ),
    (
        "维州选举  保守派联盟大胜终结工党 12 年执政",
        "保守派自由党–国家党联盟大胜，结束工党 12 年执政；Jess Wilson 将出任州长，工党领袖 Ben Carroll 丢掉自己议席。",
    ),
]


def font(path, size, index=None):
    if index is None:
        return ImageFont.truetype(path, size)
    return ImageFont.truetype(path, size, index=index)


def wrap_text(draw, text, fnt, max_width):
    """Greedy wrap. CJK chars are single units; ASCII word runs stay whole."""
    units = re.findall(r"[A-Za-z0-9][A-Za-z0-9,.'’\-]*|[^A-Za-z0-9]", text)
    lines, cur = [], ""
    for u in units:
        trial = cur + u
        if draw.textlength(trial, font=fnt) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = u.lstrip() if u == " " else u
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_kicker = font(SERIF, 22)
    f_mast = font(SERIF, 62)
    f_date = font(SERIF_REG, 26)
    f_num = font(CJK_BOLD, 30, CJK_INDEX)
    f_head = font(CJK_BOLD, 30, CJK_INDEX)
    f_body = font(CJK_REG, 23, CJK_INDEX)
    f_foot = font(SERIF_REG, 19)

    # --- masthead -------------------------------------------------------
    y = 34
    y = draw_centered(d, y, "WORLD  NEWS  ·  SIX STORIES", f_kicker, ACCENT)
    y += 6
    y = draw_centered(d, y, MASTHEAD, f_mast, INK)
    y += 12
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=4)
    y += 8
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 12
    y = draw_centered(d, y, DATE_LINE, f_date, MUTED)
    y += 18
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)
    y += 22

    # --- stories --------------------------------------------------------
    body_leading = 33
    block_gap = 16
    for i, (head, summary) in enumerate(STORIES, start=1):
        # number + headline on one line
        num_text = f"{i}  "
        num_w = d.textlength(num_text, font=f_num)
        d.text((MARGIN, y), num_text, font=f_num, fill=ACCENT)
        d.text((MARGIN + num_w, y), head, font=f_head, fill=INK)
        y += 40

        lines = wrap_text(d, summary, f_body, CONTENT_W)
        for line in lines:
            d.text((MARGIN, y), line, font=f_body, fill=INK)
            y += body_leading
        y += block_gap - body_leading  # tighten: last line already advanced
        y += body_leading
        if i < len(STORIES):
            d.line([(MARGIN, y), (W - MARGIN, y)], fill=(200, 192, 178), width=1)
            y += block_gap

    # --- footer ---------------------------------------------------------
    fy = H - 52
    d.line([(MARGIN, fy - 14), (W - MARGIN, fy - 14)], fill=RULE, width=2)
    draw_centered(d, fy, FOOTER, f_foot, MUTED)

    out = os.path.join(HERE, "news-frontpage.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}  {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
