"""Render both silent MAGI-2 teasers with Pillow, FontTools, Brotli and FFmpeg.

Source: https://huggingface.co/HyunsooCha/MAGI-2-EXL3-3.25bpw-2x-DGX-Spark
Use the fixed screening sample, not a video-quality or timing benchmark.
"""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import re
from subprocess import PIPE, Popen

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SIZE = (960, 600)
FPS = 24
K4 = {24, 12, 35, 34, 11, 28, 14, 7, 25}


def palette(dark):
    selector = '[data-theme="dark"]' if dark else ':root'
    css = (ROOT/"_includes/site.css").read_text()
    block = css.split(selector + " {", 1)[1].split("}", 1)[0]
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6});", block))


@lru_cache
def font_bytes(family, weight):
    face = TTFont(ROOT/"fonts"/(family+".woff2"))
    if "fvar" in face:
        instantiateVariableFont(face, {"wght": weight}, inplace=True)
    face.flavor = None
    buf = BytesIO()
    face.save(buf)
    return buf.getvalue()


@lru_cache
def font(size, family, weight):
    return ImageFont.truetype(BytesIO(font_bytes(family, weight)), size)


def ease(x):
    u = min(max(x, 0), 1)
    return u*u*(3-2*u)


def frame(t, colors):
    bg, paper = colors["bg-tint"], colors["bg-primary"]
    ink, dim, accent = colors["text-primary"], colors["text-secondary"], colors["accent"]
    rule = colors["border"]
    image = Image.new("RGB", SIZE, bg)
    d = ImageDraw.Draw(image)
    bounds = []

    def label(x, y, text, size, color=ink, *, heading=False, anchor="lm", weight=600):
        f = font(size, "playfair" if heading else "inter", weight)
        l, top, r, bottom = d.textbbox((x,y), text, font=f, anchor=anchor)
        if not (16 <= l < r <= 944 and 0 < top < bottom < 600):
            raise ValueError(f"Clipped label: {text}")
        for a, b, c, e in bounds:
            if l < c and r > a and top < e and bottom > b:
                raise ValueError(f"Overlapping label: {text}")
        bounds.append((l, top, r, bottom))
        d.text((x,y), text, color, font=f, anchor=anchor)

    def box(x, y, w, h, fill, radius=6):
        d.rounded_rectangle((x, y, x+w, y+h), radius, fill=fill)

    scene = int(t // 5)
    s = t % 5
    label(44, 52, "MAGI-2 EXL3", 33, accent)
    label(916, 52, ("Design goal", "36 expert layers", "Screening sample")[scene], 32, dim, anchor="rm")
    d.line((44, 94, 916, 94), rule, 4)

    if scene == 0:
        label(44, 150, "Reuse weights across steps", 57, heading=True)
        for i in range(3):
            label(445+182*i, 240, f"Step {i+1}", 33, dim, anchor="mm")
        for row, (name, desc, color) in enumerate([
            ("SSD streaming", "Read each step", ink),
            ("In memory", "Keep weights", accent),
        ]):
            y = 323+row*151
            label(44, y-23, name, 37, color)
            label(44, y+25, desc, 32, dim, weight=400)
            for i in range(3):
                x = 445+182*i
                phase = s-1.4*i
                if not row or not i:
                    # The three blocks move from disk toward the current step.
                    for j in range(3):
                        xx = x-117 + 26*ease((phase-j*.09)/.68)
                        box(xx+12*j, y-17, 8, 34, color, 2)
                else:
                    d.line((x-125,y,x-65,y),color,6)
                    d.polygon([(x-80,y-13),(x-61,y),(x-80,y+13)],color)
                active = .65 < phase < 1.95
                box(x-52,y-44,104,88,color if active else paper,9)
                d.rounded_rectangle((x-52,y-44,x+52,y+44),9,outline=color,width=4)
                for j in range(4):
                    box(x-35+j*20,y-23,11,46,paper if active else color,2)
    elif scene == 1:
        label(44, 151, "Where the extra bit goes", 58, heading=True)
        # Extra height and a contrasting fill distinguish promoted layers.
        for i in range(36):
            x, y = 48+48*(i%18), 222+89*(i//18)
            promoted = i+2 in K4
            rise = 22*ease((s-.1-1.6*i/36)/.45) if promoted else 0
            box(x,y+22-rise,37,48+rise,accent if promoted else ink,4)
        for x, c, text in [(48,ink,"27 layers at 3 bits"),(514,accent,"9 layers at 4 bits")]:
            box(x,415,22,30,c,3)
            label(x+36,430,text,33)
        label(48,514,"3.25 bits per routed weight",44,accent)
    else:
        label(44,150,"Closer to the BF16 weights",55,heading=True)
        label(44,217,"Relative squared error on sampled experts",35,dim,weight=400)
        for i, (name, n, color) in enumerate([("3 bits",1.77248,ink),("Mixed",1.44166,accent)]):
            y = 309+i*99
            label(44,y,name,40)
            box(208,y-24,500,48,rule)
            w = 500*n/2*ease(s/1.1)
            if w > 1:
                box(208,y-24,w,48,color)
            label(916,y,f"{n:.2f}%",43,color,anchor="rm")
        label(44,511,"Speed and output quality still untested",35,dim,weight=400)

    for i in range(3):
        x = 44+i*294
        box(x,563,284,5,rule,2)
        amount = min(1, max(0,t/5-i))
        if amount:
            box(x,563,284*amount,5,accent,2)
    return image


def render(dark):
    colors = palette(dark)
    path = ROOT/"media"/("magi-2-dark" if dark else "magi-2")
    frame(2.45,colors).resize((720,450), Image.Resampling.LANCZOS).save(path.with_suffix(".webp"), lossless=True)
    with Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","960x600",
                "-r",str(FPS),"-i","-","-an","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
                "-movflags","+faststart",str(path.with_suffix(".mp4"))], stdin=PIPE) as proc:
        for n in range(15*FPS):
            proc.stdin.write(frame(n/FPS,colors).tobytes())
    if proc.returncode:
        raise SystemExit(proc.returncode)


if __name__ == "__main__":
    render(False)
    render(True)
