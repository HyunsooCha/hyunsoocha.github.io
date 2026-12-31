"""Render the silent MAGI-2 explainer with Pillow and FFmpeg on macOS.

Source: https://huggingface.co/HyunsooCha/MAGI-2-EXL3-3.25bpw-2x-DGX-Spark
Use the fixed screening sample, not a video-quality or timing benchmark.
"""
from functools import lru_cache
from pathlib import Path
from subprocess import PIPE, Popen

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "media"
SIZE = (960, 600)
FPS = 24
INK, TEXT, DIM = "#11232e", "#fffdf5", "#bed0d6"
MINT, GOLD, TRACK = "#82e0c5", "#ffbd78", "#33505e"
K4 = {24, 12, 35, 34, 11, 28, 14, 7, 25}


@lru_cache
def font(size, bold):
    name = "Arial Bold.ttf" if bold else "Arial.ttf"
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/" + name, size)


def ease(x):
    u = min(max(x, 0), 1)
    return u*u*(3-2*u)


def frame(t):
    image = Image.new("RGB", SIZE, INK)
    d = ImageDraw.Draw(image)

    def label(x, y, s, size, color=TEXT, bold=True, anchor="lm"):
        f = font(size, bold)
        l, top, r, bottom = d.textbbox((x,y), s, font=f, anchor=anchor)
        assert l >= 12 and r < 948 and top >= 0 and bottom < 599, s
        d.text((x,y), s, color, font=f, anchor=anchor)

    def box(x, y, w, h, fill, radius=8):
        d.rounded_rectangle((x,y,x+w,y+h), radius, fill=fill)

    scene = int(t // 5)
    s = t % 5
    label(46, 50, "MAGI-2   /   EXL3", 29, MINT)
    label(910, 50, ["DESIGN GOAL", "36 EXPERT LAYERS", "WEIGHT ERROR"][scene], 27, DIM, True, "rm")
    d.line((46,88,914,88),TRACK,3)
    if scene == 0:
        label(46, 149, "Read once, reuse across steps", 52)
        for row, (name, color) in enumerate([("SSD streaming", GOLD), ("In memory", MINT)]):
            y = 271 + row*156
            label(46, y-15, name, 36, color)
            label(46, y+31, ["Read each step", "Keep weights"][row], 29, DIM, False)
            for i in range(3):
                x = 433 + 182*i
                phase = s-1.4*i
                d.line((x-103,y,x-56,y), TRACK, 5)
                if not row or not i:
                    for j in range(3):
                        xx = x - 109 + 54*ease((phase-j*.12)/.72)
                        box(xx-17+j*12,y-12,8,24,color,2)
                else:
                    d.polygon([(x-63,y-10),(x-48,y),(x-63,y+10)],color)
                active = .65 < phase < 1.8
                box(x-41,y-42,106,85,color if active else TRACK,10)
                for j in range(4):
                    box(x-24+j*20,y-21,13,42,INK if active else color,3)
                label(x+12,y+73,"Step "+str(i+1),28,DIM,False,"mm")
    elif scene == 1:
        label(46,149,"Spend bits where they help",52)
        for i in range(36):
            x, y = 48+48*(i%18), 219+78*(i//18)
            hi = i+2 in K4 and s > .3+2.4*i/36
            box(x,y,38,61,GOLD if hi else MINT,5)
        for x, c, text in [(48,MINT,"27 layers at 3 bits"),(514,GOLD,"9 layers at 4 bits")]:
            box(x,402,22,30,c,3)
            label(x+36,417,text,34)
        label(48,514,"3.25 bits per routed weight",42,MINT)
    else:
        label(46,149,"Closer to the BF16 weights",52)
        label(46,207,"Relative squared error on sampled experts",35,DIM,False)
        for i, (name, n, color) in enumerate([("3 bits",1.77248,GOLD),("Mixed",1.44166,MINT)]):
            y = 300+i*100
            label(46,y,name,40)
            box(208,y-24,505,48,TRACK)
            w = 505*n/2*ease((s-.22*i)/1.15)
            if w > 1:
                box(208,y-24,w,48,color)
            label(911,y,f"{n:.2f}%",45,color,True,"rm")
        label(46,514,"Speed and output quality still untested",33,DIM,False)
    for i in range(3):
        x = 48 + i*292
        box(x,563,278,5,TRACK,2)
        amount = min(1, max(0,t/5-i))
        if amount:
            box(x,563,278*amount,5,MINT,2)
    return image


if __name__ == "__main__":
    frame(2.45).resize((720,450), Image.Resampling.LANCZOS).save(OUT/"magi-2.webp", quality=93)
    with Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","960x600",
                "-r",str(FPS),"-i","-","-an","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
                "-movflags","+faststart",str(OUT/"magi-2.mp4")], stdin=PIPE) as proc:
        for n in range(15*FPS):
            proc.stdin.write(frame(n/FPS).tobytes())
    if proc.returncode:
        raise SystemExit(proc.returncode)
