"""Render reviewed bilingual word cues to independent transparent Premiere clips."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from io import BytesIO
import json
import math
from pathlib import Path
import subprocess

import freetype as ft
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import uharfbuzz as hb


CREAM = (255, 251, 243)
LAVENDER = (225, 221, 248)
SHADOW = (15, 9, 22)
GOLD = ((255, 239, 204), (255, 178, 86))


def unit(x):
    return max(0, min(1, x))


def smooth(x):
    x = unit(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - unit(x)) ** 3


class Typography:
    def __init__(self, arabic, english):
        self.arabic = arabic.read_bytes()
        self.face = hb.Face(self.arabic)
        self.english = english.read_bytes()

    @lru_cache(maxsize=500)
    def mask(self, word, size):
        face = ft.Face(BytesIO(self.arabic))
        try:
            axes = face.get_variation_info().axes
            face.set_var_design_coords([min(a.maximum, 890) if a.tag == "wght" else a.default for a in axes])
        except ft.FT_Exception:
            pass
        face.set_pixel_sizes(0, size)
        font = hb.Font(self.face)
        font.scale = (size * 64, size * 64)
        font.set_variations({"wght": 890})
        hb.ot_font_set_funcs(font)
        buf = hb.Buffer()
        buf.add_str(word)
        buf.direction = "rtl"
        buf.script = "Arab"
        buf.language = "ar"
        hb.shape(font, buf)
        mask = Image.new("L", (1000, 250))
        x, base = 16, 150
        for glyph, pos in zip(buf.glyph_infos, buf.glyph_positions):
            face.load_glyph(glyph.codepoint, ft.FT_LOAD_RENDER)
            slot = face.glyph
            bm = slot.bitmap
            if bm.width and bm.rows:
                bitmap = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer), "raw", "L", bm.pitch, 1)
                left = round(x + pos.x_offset / 64 + slot.bitmap_left)
                top = round(base - pos.y_offset / 64 - slot.bitmap_top)
                mask.paste(255, (left, top, left + bm.width, top + bm.rows), bitmap)
            x += pos.x_advance / 64
        bbox = mask.getbbox()
        if not bbox:
            raise ValueError(f"No Arabic glyphs for {word!r}")
        return mask.crop(bbox), base - bbox[1]

    @lru_cache(maxsize=220)
    def english_mask(self, value, size):
        font = ImageFont.truetype(BytesIO(self.english), size)
        try:
            axes = font.get_variation_axes()
            font.set_variation_by_axes([min(a["maximum"], 640) if a["name"] == b"Weight" else a["default"] for a in axes])
        except (OSError, AttributeError):
            pass
        l, t, r, b = font.getbbox(value)
        mask = Image.new("L", (max(1, r-l), max(1, b-t)))
        ImageDraw.Draw(mask).text((-l,-t), value, font=font, fill=255)
        return mask


def glyph_art(mask, color, highlight=False):
    pad = 13
    matte = Image.new("L", (mask.width + 2*pad, mask.height + 2*pad))
    matte.paste(mask, (pad,pad))
    art = Image.new("RGBA", matte.size, SHADOW)
    art.putalpha(matte.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3.2)).point(lambda x: round(.88*x)))
    close = Image.new("RGBA", matte.size, SHADOW)
    close.putalpha(matte.filter(ImageFilter.MaxFilter(3)).point(lambda x: round(.66*x)))
    art.alpha_composite(close)
    fill = Image.new("RGBA", matte.size, color)
    if highlight:
        draw = ImageDraw.Draw(fill)
        for y in range(matte.height):
            u = smooth((y-pad)/max(1,mask.height))
            c = tuple(round(a+(b-a)*u) for a,b in zip(*GOLD))
            draw.line((0,y,matte.width,y), fill=(*c,255))
    fill.putalpha(matte)
    art.alpha_composite(fill)
    return art


def place(target, image, x, y, opacity=1, scale=1):
    if opacity <= .005:
        return
    if abs(scale-1) > .004:
        size = tuple(max(1, round(v*scale)) for v in image.size)
        x += (image.width-size[0])/2
        y += (image.height-size[1])/2
        image = image.resize(size, Image.Resampling.LANCZOS)
    if opacity < .999:
        work = image.copy()
        work.putalpha(image.getchannel("A").point(lambda x: round(x*opacity)))
        image = work
    target.alpha_composite(image, (round(x),round(y)))


class Group:
    def __init__(self, data, tp):
        self.start = data["start"]
        self.end = data["end"]
        self.mode = data.get("motion", "rise")
        self.baseline = data.get("baseline", 1500)
        self.accent = data.get("accent")
        self.hero = self.mode == "hit"
        gap = 21
        words = data["words"]
        for size in range(84 if self.hero else 74, 43, -2):
            raw = [tp.mask(word, size + (4 if i==self.accent else 0)) for i,(word,_) in enumerate(words)]
            width = sum(mask.width for mask,_ in raw) + gap * (len(raw)-1)
            if width <= 777:
                break
        if width > 777:
            raise ValueError(f"Overlong Arabic group: {words}")
        self.art = []
        right = (910 + width)/2
        for i, ((mask,asc), (_,onset)) in enumerate(zip(raw,words)):
            right -= mask.width
            self.art.append((right-13, 133-asc-13, onset, glyph_art(mask, CREAM),
                             glyph_art(mask, CREAM, True) if i==self.accent else None))
            right -= gap
        self.en = glyph_art(tp.english_mask(data["en"], 32 if self.hero else 29), LAVENDER) if data["en"] else None

    def draw(self, frame, at):
        block = Image.new("RGBA", (910, 247))
        age = at - self.start
        left = self.end - at
        limit = self.end - self.start
        enter = ease_out((age + .25)/min(7, max(3, limit*.57)))
        leave = smooth(left/min(4, max(2, limit*.20)))
        for x,y,onset,plain,gold in self.art:
            if at < onset:
                continue
            since = at-onset
            snap = ease_out((since+.28)/min(4.2,max(2.1,(self.end-onset)*.7)))
            initial = ease_out((since+1)/2.8)
            tint = smooth((since+1)/3.15)
            picture = Image.blend(plain, gold, tint) if gold is not None else plain
            pulse = math.sin(math.pi*since/7) if gold is not None and since<7 else 0
            place(block, picture, x + 27*(1-snap), y + 21*(1-snap)-8*pulse,
                  initial, .86+.14*snap+.103*pulse)
        if self.en:
            u = ease_out(age/4.5)
            place(block,self.en,(910-self.en.width)/2,174+9*(1-u),u)
        x,y,rotation = {
            "rise":(26,83,-2.0),
            "slide":(96,25,2.5),
            "hit":(20,60,-3.1),
            "drop":(-45,-61,-1.8),
        }[self.mode]
        angle = rotation*(1-enter)
        if abs(angle)>.16:
            block = block.rotate(angle, resample=Image.Resampling.BICUBIC)
        bounce = math.sin(math.pi*enter)*(.135 if self.hero else .083)
        inner_scale = (.73 if self.hero else .79)+( .27 if self.hero else .21)*enter+bounce
        place(frame,block,85+x*(1-enter)-29*(1-leave),
              self.baseline-133+y*(1-enter)-22*(1-leave),
              ease_out((age+1)/3.0)*leave, inner_scale*(.95+.05*leave))


def validate(cuts):
    used_names = set()
    for cut in cuts:
        name = cut["name"]
        if Path(name).name != name or Path(name).suffix.lower() != ".mov" or name.casefold() in used_names:
            raise ValueError(f"Expected a unique local MOV filename: {name}")
        used_names.add(name.casefold())
        if cut["frames"] < 1:
            raise ValueError(f"Invalid frame count for {cut['name']}")
        previous = 0
        for group in cut["groups"]:
            a,b = group["start"],group["end"]
            if not previous<=a<b<=cut["frames"]:
                raise ValueError(f"Invalid or overlapping caption group: {group}")
            previous = b
            onsets = [t for _,t in group["words"]]
            if not 1<=len(onsets)<=3 or sorted(onsets)!=onsets or not a<=onsets[0]<=onsets[-1]<b:
                raise ValueError(f"Invalid progressive word cues: {group}")
            accent = group.get("accent")
            if accent is not None and (not isinstance(accent,int) or not 0<=accent<len(onsets)):
                raise ValueError(f"Accent is outside its word group: {group}")
            if group.get("motion","rise") not in {"rise","slide","drop","hit"}:
                raise ValueError(f"Unknown caption motion: {group}")


def render(cut, output, tp, fps, size=(1080,1920)):
    target = output/cut["name"]
    temp = target.with_suffix(".render.mov")
    groups = iter([Group(data,tp) for data in cut["groups"]])
    current = next(groups, None)
    cmd = ["ffmpeg","-nostdin","-hide_banner","-v","error","-y",
           "-f","rawvideo","-pix_fmt","rgba","-s",f"{size[0]}x{size[1]}","-r",str(fps),"-i","pipe:0",
           "-an","-threads","2","-c:v","png","-pred","mixed","-pix_fmt","rgba",str(temp)]
    scale = min(size[0]/1080,size[1]/1920)
    lateral = (size[0] - 1080*scale)/2
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as job:
        try:
            for at in range(cut["frames"]):
                while current is not None and at>=current.end:
                    current = next(groups,None)
                frame = Image.new("RGBA",(1080,1920))
                if current is not None and current.start<=at:
                    current.draw(frame,at)
                if size != (1080,1920):
                    mapped = Image.new("RGBA",size)
                    box = frame.getchannel("A").getbbox()
                    if box:
                        x0,y0,x1,y1 = box
                        cropped = frame.crop(box).resize(
                            (max(1,round((x1-x0)*scale)),max(1,round((y1-y0)*scale))),
                            Image.Resampling.LANCZOS
                        )
                        mapped.alpha_composite(cropped,(round(lateral+x0*scale),round(y0*size[1]/1920)))
                    frame = mapped
                job.stdin.write(frame.tobytes())
        finally:
            job.stdin.close()
        if job.wait():
            raise RuntimeError(f"FFmpeg failed for {target}")
    temp.replace(target)
    print(f"{cut['name']}: {len(cut['groups'])} groups",flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cue_json", type=Path)
    parser.add_argument("output",type=Path)
    assets = Path(__file__).resolve().parent.parent/"assets"
    parser.add_argument("--arabic-font",type=Path,default=assets/"NotoKufiArabic.ttf")
    parser.add_argument("--english-font",type=Path,default=assets/"Geist.ttf")
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--validate-only",action="store_true")
    args = parser.parse_args()
    data = json.loads(args.cue_json.read_text(encoding="utf-8-sig"))
    size = tuple(data.get("size",[1080,1920]))
    if len(size)!=2 or any(type(n) is not int or n<64 for n in size):
        raise ValueError("size must be two integer dimensions of at least 64 pixels")
    if not isinstance(data["fps"],(float,int)) or data["fps"]<=0 or args.workers<1:
        raise ValueError("Frame rate and worker count must be positive")
    cuts = data["clips"]
    validate(cuts)
    print(f"{sum(len(c['groups']) for c in cuts)} word groups in {len(cuts)} shots")
    if args.validate_only:
        return
    args.output.mkdir(parents=True,exist_ok=True)
    tp = Typography(args.arabic_font,args.english_font)
    with ThreadPoolExecutor(max_workers=args.workers) as p:
        tasks = [p.submit(render,cut,args.output,tp,data["fps"],size) for cut in cuts]
        for task in tasks:
            task.result()


if __name__=="__main__":
    main()
