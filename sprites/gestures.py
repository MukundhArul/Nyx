"""Render a side-by-side proof using both baked sheets and their frame timings."""
from itertools import accumulate
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).parent


def sequence(character, petting):
    rows = json.loads((ROOT / f"{character}.json").read_text(encoding="utf8"))["animations"]
    with Image.open(ROOT / f"{character}.png") as sheet:
        names = ("RUB", "CHIN", "BOOP") if petting else (
            "CUDDLE" if character == "nyx" else "SHADES", "TILT", "EAR_FLICK",
            "SNEEZE", "BLINK", "LOAF", "SETTLE", "DREAM", "WAKE")
        for name in names:
            row = rows["SETTLE" if name == "WAKE" else name]
            y = row["row"]*80
            tiles = []
            for i, delay in enumerate(row["durationsMs"]):
                tile = sheet.crop((80*i, y, 80*i+80, y+80))
                tiles.append((tile, 20 if name == "WAKE" else delay))
            if name == "WAKE":
                tiles.reverse()
            if name in ("RUB", "CHIN"):
                tiles[16:16] = tiles[8:16]*2
            yield tiles


def build(petting=False):
    frames, delays = [], []
    for pair in zip(sequence("nyx", petting), sequence("billy", petting)):
        # Match the two starts without stretching either character's timing.
        ends = [list(accumulate(delay for _, delay in row)) for row in pair]
        previous = 0
        for end in sorted(set(ends[0] + ends[1])):
            canvas = Image.new("RGB", (192, 96), "#e4e5ef")
            for side, row in enumerate(pair):
                index = next((i for i, value in enumerate(ends[side]) if value >= end), -1)
                tile = row[index][0]
                canvas.paste(tile, (8+96*side, 8), tile)
            frames.append(canvas.resize((576, 288), Image.Resampling.NEAREST))
            delays.append(end-previous)
            previous = end
        delays[-1] += 320
    output = "petting.gif" if petting else "gestures.gif"
    frames[0].save(ROOT / output, save_all=True, append_images=frames[1:],
                   duration=delays, loop=0)


def perch_preview():
    """Compare the real sitting loops on two illustrative moving ledges."""
    cats = []
    for name in ("nyx", "billy"):
        row = json.loads((ROOT / f"{name}.json").read_text(encoding="utf8"))["animations"]["PERCH"]
        y = row["row"]*80
        with Image.open(ROOT / f"{name}.png") as sheet:
            cats.append((sheet.crop((0, y, sheet.width, y+80)), row["durationsMs"][0]))
    frames = []
    for ms in range(0, 14400, 40):
        sky = Image.new("RGB", (240, 124), "#a4a6dc")
        brush = ImageDraw.Draw(sky)
        for j, color in enumerate(("#b8b7e7", "#cec4eb", "#e5cfe6", "#f0dcdd")):
            brush.rectangle((0, 24+j*24, 240, 123), fill=color)
        for x, y in ((12, 14), (96, 31), (131, 23), (218, 12), (231, 77), (19, 62)):
            brush.line((x-1, y, x+1, y), fill="#fff4d6")
            brush.line((x, y-1, x, y+1), fill="#fff4d6")
        for index, (sheet, step) in enumerate(cats):
            phase = math.tau*ms/4800 + index*math.pi
            x = 10+index*120+round(7*math.sin(phase))
            y = 97+round(10*math.cos(phase))
            brush.rounded_rectangle((x, y, x+99, 134), 3, "#27273f")
            brush.rectangle((x+1, y+12, x+98, 134), fill="#414261")
            for j, color in enumerate(("#f5a7ae", "#f9d189", "#9de5ce")):
                brush.rectangle((x+78+j*6, y+5, x+80+j*6, y+7), fill=color)
            u = ms//step%24*80
            tile = sheet.crop((u, 0, u+80, 80))
            sky.paste(tile, (x+10, y-76), tile)
        frames.append(sky.resize((480, 248), Image.Resampling.NEAREST))
    frames[0].save(ROOT / "perch.gif", save_all=True, append_images=frames[1:], duration=40, loop=0)


if __name__ == "__main__":
    build()
    build(petting=True)
    perch_preview()
