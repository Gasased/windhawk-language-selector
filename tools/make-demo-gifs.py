"""Cuts the README's demo GIFs from the real VM recordings made by tools/record.py.
    python tools/make-demo-gifs.py [hero] [why] [everywhere]     -> assets/*.gif
Every pixel of Windows and of the panel is the recording; only the captions, key labels, the spotlight and the
camera (crop and zoom) are added here. STILL=<seconds> writes one PNG to shots/ instead.
"""
import json, math, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC, OUT = os.path.join(ROOT, 'vm-share', 'rec'), os.path.join(ROOT, 'assets')
SW, SH = 1600, 900           # recording
W, H, FPS = 960, 540, 20     # GIF
F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s)
SB, UI = 'seguisb.ttf', 'segoeui.ttf'
ACC = (0x00, 0x5F, 0xB8)

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def smooth(t, a, b): p = clamp((t - a) / (b - a)); return p * p * (3 - 2 * p)

class Clip:
    """Frames by time; times only go forward."""
    def __init__(self, name):
        meta = json.load(open(os.path.join(REC, name + '.json')))
        self.times, self.keys, self.i = meta['frames'], meta['keys'], -1
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', os.path.join(REC, name + '.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE)
    def at(self, t):
        while self.i < 0 or (self.i + 1 < len(self.times) and self.times[self.i + 1] <= t):
            b = self.p.stdout.read(SW * SH * 3)
            if len(b) < SW * SH * 3: break
            self.i += 1; self.img = Image.frombytes('RGB', (SW, SH), b)
        return self.img
    def key(self, label, n=0): return [t for t, l, d in self.keys if l == label and d][n]

def camera(img, x, y, w):
    """crop of width w (16:9) with its top left corner at x, y -> GIF size"""
    h = w * H / W
    x, y = clamp(x, 0, SW - w), clamp(y, 0, SH - h)
    if w == W: return img.crop((round(x), round(y), round(x) + W, round(y) + H))
    return img.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))

def with_alpha(img, fn, a):
    """draws fn on an overlay and blends it in with opacity a"""
    if a <= 0: return img
    o = Image.new('RGBA', img.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(o))
    if a < 1: o.putalpha(o.getchannel('A').point(lambda v: int(v * a)))
    return Image.alpha_composite(img.convert('RGBA'), o).convert('RGB')

def pill(d, cx, cy, text, size=21, fill=(24, 26, 32, 235), fg=(255, 255, 255, 255), pad=18):
    f = F(SB, size); w = f.getlength(text); h = size * 1.95
    d.rounded_rectangle([cx - w / 2 - pad, cy - h / 2, cx + w / 2 + pad, cy + h / 2], h / 2, fill=fill)
    d.text((cx, cy), text, font=f, fill=fg, anchor='mm')

def keycaps(img, names, down, a, x=None, y=H - 62):
    def draw(d):
        f = F(SB, 19); ws = [max(50, f.getlength(n) + 34) for n in names]
        cx = W - 28 - sum(ws) - 30 * (len(ws) - 1) if x is None else x
        for i, (n, w) in enumerate(zip(names, ws)):
            if i: d.text((cx + 15, y + 19), '+', font=F(SB, 19), fill=(90, 96, 108, 255), anchor='mm'); cx += 30
            dy = 3 if down else 0
            d.rounded_rectangle([cx, y + 4, cx + w, y + 43], 8, fill=(172, 180, 194, 255))
            d.rounded_rectangle([cx, y + dy, cx + w, y + 38 + dy], 8, fill=(222, 234, 252, 255) if down else (255, 255, 255, 255), outline=(188, 196, 208, 255))
            d.text((cx + w / 2, y + 19 + dy), n, font=f, fill=(34, 38, 46, 255), anchor='mm'); cx += w
    return with_alpha(img, draw, a)

def show_keys(img, t, presses, **at):
    """presses = [(time, [names], down seconds)]: the label stays long enough to be read"""
    for t0, names, dn in presses:
        if t0 - 0.12 <= t < t0 + max(dn, 0.25) + 0.75:
            img = keycaps(img, names, t0 <= t < t0 + max(dn, 0.25), min(smooth(t, t0 - 0.12, t0), 1 - smooth(t, t0 + max(dn, 0.25) + 0.45, t0 + max(dn, 0.25) + 0.75)), **at)
    return img

def write(name, frame, dur):
    if os.environ.get('STILL'):
        want = float(os.environ['STILL'])
        for i in range(int(want * FPS) + 1): im = frame(i / FPS)
        im.save(os.path.join(ROOT, 'shots', f'still-{name}.png')); return
    tmp = tempfile.mkdtemp(prefix='gif-'); n = round(dur * FPS)
    for i in range(n): frame(i / FPS).save(os.path.join(tmp, f'f{i:04d}.png'), compress_level=1)
    dst = os.path.join(OUT, name + '.gif')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, 'f%04d.png'), '-vf',
                    'split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', dst], check=True)
    shutil.rmtree(tmp)
    subprocess.run(['npx', '--yes', 'gifsicle', '-O3', '-b', dst], check=True, shell=True)
    print(f'{name}.gif {n} frames {dur:.1f} s {os.path.getsize(dst) // 1024} KB')

def crossfade(first, dur, frame, fade=0.35):
    """the last moments melt into frame 0, so the loop has no jump"""
    def f(t):
        im = frame(t)
        if t == 0: first.append(im)
        return Image.blend(im, first[0], smooth(t, dur - fade, dur)) if t > dur - fade else im
    return f

def hero():
    c = Clip('hero'); dur = c.times[-1] - 0.25
    presses = [(c.key('Alt+Shift', i), ['Alt', 'Shift'], 0.2) for i in range(3)]
    def frame(t):
        im = camera(c.at(t + 0.25), 214, 52, W)
        return show_keys(im, t + 0.25, presses)
    write('demo', crossfade([], dur, frame), dur)

def why():
    a, b = Clip('default'), Clip('withmod')
    ka, kb = a.key('Win'), b.key('Win')
    pre, la, lb = 1.0, 5.2, 7.2                 # seconds before the keys, length of each half
    caret = (344, 226)                          # recording pixels: the text cursor when Win+Space is pressed
    fly = (1040, 534, 1584, 811)                # Windows' switcher
    s = W / SW
    first = []
    def half_a(t):
        im = camera(a.at(ka - pre + t), 0, 0, SW)
        im = show_keys(im, t, [(pre, ['Win', 'Space'], 2.6)], x=397, y=434)
        k = smooth(t, pre + 1.75, pre + 2.15) * (1 - smooth(t, la - 1.25, la - 0.95))      # the switcher is on screen
        if k > 0:
            dim = Image.blend(im, Image.new('RGB', im.size, (18, 22, 34)), 0.42 * k)
            m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
            d.rounded_rectangle([v * s for v in fly], 8, fill=255)
            d.rounded_rectangle([(caret[0] - 118) * s, (caret[1] - 34) * s, (caret[0] + 26) * s, (caret[1] + 34) * s], 8, fill=255)
            im = Image.composite(im, dim, m)
            def arrow(d):
                x0, y0 = (caret[0] + 40) * s, (caret[1] + 16) * s; x1, y1 = (fly[0] - 14) * s, (fly[1] + 100) * s
                p = smooth(t, pre + 1.95, pre + 2.6); n = 46
                pts = []
                for i in range(int(n * p) + 1):
                    u = i / n; cx, cy = x0 + (x1 - x0) * 0.35, y1
                    pts.append(((1 - u) ** 2 * x0 + 2 * u * (1 - u) * cx + u * u * x1, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * cy + u * u * y1))
                for i in range(0, len(pts) - 1, 2): d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 255), width=4)
                if p >= 1: d.polygon([(x1 + 8, y1), (x1 - 8, y1 - 9), (x1 - 8, y1 + 9)], fill=(255, 255, 255, 255))
                d.text(((caret[0] + 52) * s, caret[1] * s), 'you type here', font=F(SB, 19), fill=(255, 255, 255, 255), anchor='lm')
                d.text(((fly[0] + fly[2]) / 2 * s, (fly[1] - 24) * s), 'the language shows up here', font=F(SB, 19), fill=(255, 255, 255, 255), anchor='mm')
            im = with_alpha(im, arrow, k)
        return with_alpha(im, lambda d: pill(d, W / 2, 32, 'Windows 11'), 1)
    def half_b(t):
        z = smooth(t, pre + 1.75, pre + 2.75)     # push in once the panel is there
        w = SW + (W - SW) * z
        im = camera(b.at(kb - pre + t), 214 * z, 52 * z, w)
        im = show_keys(im, t, [(pre, ['Win', 'Space'], 2.6)], x=700, y=434)
        return with_alpha(im, lambda d: pill(d, W / 2, 32, 'With Inline Language Switcher', fill=ACC + (245,)), 1)
    keep = []
    def frame(t):
        if t < la:
            im = half_a(t); keep[:] = [im]
            return im
        im = half_b(t - la)
        return Image.blend(keep[0], im, smooth(t, la, la + 0.3)) if t < la + 0.3 else im
    dur = la + lb
    write('why', crossfade(first, dur, frame), dur)

def everywhere():
    # (clip, caption, which Alt+Shift, camera x, y, width): real apps, one switch each
    shots = [('edge', 'Browser', 0, 236, 170, 1130), ('settings', 'Settings', 1, 320, 20, W),
             ('search', 'Taskbar search', 0, 150, 360, W), ('start', 'Start menu', 0, 280, 40, W), ('hero', 'Notepad', 1, 214, 52, W)]
    part, pre = 1.9, 0.45
    clips = [Clip(s[0]) for s in shots]; last = [None]
    def shot(i, t):
        c, (_, cap, n, x, y, w) = clips[i], shots[i]; k = c.key('Alt+Shift', n)
        im = camera(c.at(max(0, k - pre + t)), x, y, w)
        im = show_keys(im, t, [(pre, ['Alt', 'Shift'], 0.2)])
        return with_alpha(im, lambda d: pill(d, W - 28 - (F(SB, 21).getlength(cap) / 2 + 18), 34, cap, fill=ACC + (245,)), 1)
    def frame(t):
        i = min(int(t / part), len(shots) - 1); u = t - i * part
        im = shot(i, u)
        if i and u < 0.25: im = Image.blend(last[0], im, smooth(u, 0, 0.25))
        else: last[0] = im
        return im
    dur = part * len(shots)
    write('everywhere', crossfade([], dur, frame, 0.25), dur)

if __name__ == '__main__':
    for n in sys.argv[1:] or ['hero', 'why', 'everywhere']: dict(hero=hero, why=why, everywhere=everywhere)[n]()
