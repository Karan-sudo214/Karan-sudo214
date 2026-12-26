from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT
W, H = 640, 208
random.seed(7)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
bold = ImageFont.truetype(FONT + "-Bold.ttf", 30)
regular = ImageFont.truetype(FONT + ".ttf", 14)
mono = ImageFont.truetype(FONT + "Mono.ttf", 8)
tiny = ImageFont.truetype(FONT + "-Bold.ttf", 8)

def glow(base, box, color, blur):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=color)
    return Image.alpha_composite(base, layer.filter(ImageFilter.GaussianBlur(blur)))

def banner_background():
    im = Image.new("RGBA", (W, H), (5, 9, 22, 255))
    for box, color in [
        ((365, -25, 665, 240), (13, 43, 69, 110)),
        ((520, -50, 690, 100), (43, 17, 75, 70)),
        ((-100, 140, 280, 280), (7, 26, 48, 90)),
    ]:
        im = glow(im, box, color, 48)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(12, W, 24):
        d.line((x, 0, x, H), fill=(89, 139, 183, 12))
    for y in range(12, H, 24):
        d.line((0, y, W, y), fill=(89, 139, 183, 12))
    for _ in range(42):
        x, y, r = random.randrange(W), random.randrange(H), random.choice((1, 1, 2))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(145, 216, 255, 65))
    d.rounded_rectangle((8, 8, W-8, H-8), radius=12, outline=(101, 166, 206, 60))
    d.rounded_rectangle((34, 32, 153, 52), radius=10, fill=(23, 47, 72, 190), outline=(97, 206, 232, 100))
    d.ellipse((43, 39, 49, 45), fill=(89, 235, 211, 255))
    d.text((56, 38), "BUILDING IN PUBLIC", font=tiny, fill=(171, 225, 242, 235))
    d.text((32, 70), "KARAN MADAN", font=bold, fill=(242, 248, 255, 255))
    d.rounded_rectangle((33, 111, 250, 113), radius=1, fill=(67, 210, 237, 220))
    d.text((33, 127), "AI & MACHINE LEARNING STUDENT", font=regular, fill=(174, 204, 229, 255))
    d.text((34, 153), "DEVELOPER / BUILDER / HACKATHON ENTHUSIAST", font=mono, fill=(112, 169, 202, 245))
    d.text((34, 184), "LEARN  •  BUILD  •  IMPROVE  •  REPEAT", font=tiny, fill=(93, 128, 160, 210))
    return im

def sphere(t):
    size = 132
    c = size / 2
    yy, xx = np.mgrid[0:size, 0:size]
    X, Y = (xx-c)/(c*.92), (yy-c)/(c*.92)
    rr = X*X + Y*Y
    inside = rr <= 1
    Z = np.sqrt(np.maximum(0, 1-rr))
    light = np.maximum(0, X*(-.48) + Y*(-.52) + Z*.72)
    shade = np.clip(.16 + .44*Z + .67*light**10, 0, 1)
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:,:,0] = np.clip(8 + 45*shade + 15*(1-Z), 0, 255)
    arr[:,:,1] = np.clip(34 + 132*shade + 18*(1-Z), 0, 255)
    arr[:,:,2] = np.clip(75 + 160*shade + 22*(1-Z), 0, 255)
    arr[:,:,3] = (inside*255).astype(np.uint8)
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for lat in (-.7, -.4, 0, .4, .7):
        ry = math.sqrt(1-lat*lat)*c*.92
        y = c-lat*c*.92
        d.ellipse((c-ry, y-ry*.18, c+ry, y+ry*.18), outline=(110, 235, 255, 78), width=1)
    for k in range(6):
        phi = t*.9 + k*math.pi/6
        pts = []
        for j in range(65):
            theta = -math.pi/2 + j*math.pi/64
            pts.append((c+math.cos(theta)*math.cos(phi)*c*.92, c+math.sin(theta)*c*.92))
        d.line(pts, fill=(130, 231, 255, 60), width=1)
    d.ellipse((c-c*.92, c-c*.92, c+c*.92, c+c*.92), outline=(148, 237, 255, 190), width=2)
    shine = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    x = c-20+3*math.sin(t)
    ImageDraw.Draw(shine).ellipse((x-24, c-39, x+8, c-19), fill=(238, 255, 255, 85))
    return Image.alpha_composite(im, shine.filter(ImageFilter.GaussianBlur(7)))

def build_banner():
    base = banner_background()
    frames = []
    cx, cy = 493, 103
    for i in range(12):
        t = math.tau*i/12
        im = base.copy()
        for j, (rx, ry, angle, color) in enumerate([
            (114, 38, -20, (64, 222, 255, 155)),
            (103, 54, 28, (145, 109, 255, 105)),
        ]):
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((cx-rx, cy-ry, cx+rx, cy+ry), outline=color, width=2)
            ring = ring.rotate(angle+4*math.sin(t+j), resample=Image.Resampling.BICUBIC, center=(cx, cy))
            im = Image.alpha_composite(im, ring)
        im.alpha_composite(sphere(t), (int(cx-66), int(cy-66)))
        d = ImageDraw.Draw(im, "RGBA")
        a = t*1.5
        x, y = cx+113*math.cos(a), cy+38*math.sin(a)
        d.ellipse((x-8, y-8, x+8, y+8), fill=(90, 224, 255, 60))
        d.ellipse((x-4, y-4, x+4, y+4), fill=(220, 255, 255, 240))
        frames.append(im.convert("RGB"))
    frames[0].save(OUT/"banner.gif", save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True, disposal=1)

def connect_background():
    w, h = 640, 152
    im = Image.new("RGBA", (w, h), (5, 9, 22, 255))
    im = glow(im, (380, -15, 670, 170), (16, 62, 91, 95), 40)
    im = glow(im, (510, -30, 690, 80), (60, 24, 92, 65), 40)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(12, w, 24):
        d.line((x, 0, x, h), fill=(89, 139, 183, 12))
    for y in range(8, h, 24):
        d.line((0, y, w, y), fill=(89, 139, 183, 12))
    d.rounded_rectangle((7, 7, w-7, h-7), radius=12, outline=(101, 166, 206, 65))
    d.text((50, 27), "LET'S CONNECT", font=bold, fill=(243, 248, 255, 255))
    d.text((52, 66), "Have an idea? Let's build something meaningful.", font=regular, fill=(170, 203, 227, 255))
    d.text((52, 91), "OPEN TO LEARNING / COLLABORATION / CREATIVE PROJECTS", font=mono, fill=(108, 160, 195, 245))
    d.ellipse((9, 65, 39, 95), outline=(66, 222, 255, 110), width=1)
    for i in range(18):
        a = math.tau*i/18
        d.point((24+21*math.cos(a), 78+13*math.sin(a)), fill=(90, 212, 255, 100))
    return im

def build_connect():
    base = connect_background()
    frames = []
    w, h = 640, 152
    for i in range(12):
        t = math.tau*i/12
        im = base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        cards = [
            (421, "GITHUB", "Projects & experiments", (88, 216, 245)),
            (526, "VORYNEXA", "Placement prep product", (164, 140, 255)),
        ]
        for j, (x, label, desc, accent) in enumerate(cards):
            y = 42 + int(3*math.sin(t+j*math.pi))
            d.rounded_rectangle((x, y+5, x+92, y+91), radius=12, fill=(0, 0, 0, 80))
            d.rounded_rectangle((x, y, x+92, y+86), radius=12, fill=(19, 31, 56, 225), outline=(*accent, 170), width=1)
            d.rounded_rectangle((x+10, y+10, x+33, y+33), radius=7, fill=(30, 54, 82, 245), outline=(*accent, 165), width=1)
            if j == 0:
                d.ellipse((x+17, y+16, x+26, y+25), outline=(236, 247, 255, 255), width=1)
                d.arc((x+17, y+18, x+26, y+27), start=180, end=350, fill=(236, 247, 255, 255), width=1)
            else:
                d.polygon([(x+17, y+16), (x+27, y+16), (x+22, y+27)], fill=(200, 190, 255, 255))
            d.text((x+10, y+42), label, font=tiny, fill=(238, 246, 255, 255))
            d.text((x+10, y+58), desc, font=ImageFont.truetype(FONT+".ttf", 6), fill=(157, 184, 210, 245))
            sx, sy = x+77+2*math.sin(t+j), y+12+2*math.cos(t+j)
            d.ellipse((sx-2, sy-2, sx+2, sy+2), fill=(*accent, 240))
        frames.append(im.convert("RGB"))
    frames[0].save(OUT/"connect.gif", save_all=True, append_images=frames[1:], duration=120, loop=0, optimize=True, disposal=1)

if __name__ == "__main__":
    build_banner()
    build_connect()
    print("Generated banner.gif and connect.gif")
