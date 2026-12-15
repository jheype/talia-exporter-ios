#!/usr/bin/env python3
"""Talia iOS tutorial renderer: portrait 1080x1920, real app frames, web-series look.

Usage: render.py spec.json out.mp4 [--preview SECONDS_LIST]
The spec lists scenes (frame, box, tap, caption, narration span) and the audio file.
"""
import json, math, subprocess, sys, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PW, PH = 760, 1645                 # phone screen size (1242x2688 scaled)
PX, PY = (W - PW) // 2, 40         # phone position
RADIUS = 48
SCALE_PT = PW / 414.0              # app points -> px
BLUE = (79, 124, 255)
FONT_DIR = '/usr/share/fonts/opentype/inter/'
F_SEMI = FONT_DIR + 'Inter-SemiBold.otf'
F_BOLD = FONT_DIR + 'Inter-Bold.otf'
F_MED = FONT_DIR + 'Inter-Medium.otf'
F_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
TRANS = 0.6                        # screen transition length (s)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


# ---------- static layers ----------
def background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.6)) ** 2)
    t = np.clip(d, 0, 1)[..., None]
    inner = np.array([22, 37, 75], np.float32)
    outer = np.array([13, 21, 47], np.float32)
    bg = inner * (1 - t) + outer * t
    return bg.astype(np.uint8)


def rounded_mask(w, h, r, scale=4):
    m = Image.new('L', (w * scale, h * scale), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * scale - 1, h * scale - 1], r * scale, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def shadow_layer():
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([PX, PY + 18, PX + PW, PY + PH + 18], RADIUS, fill=150)
    m = m.filter(ImageFilter.GaussianBlur(36))
    return np.asarray(m, np.float32)[..., None] / 255.0


# ---------- text ----------
def text_img(text, font, size, fill, spacing=0):
    f = ImageFont.truetype(font, size)
    if spacing:
        widths = [f.getlength(ch) for ch in text]
        tw = int(sum(widths) + spacing * (len(text) - 1)) + 4
    else:
        tw = int(f.getlength(text)) + 4
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (tw, asc + desc + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spacing:
        x = 0
        for ch, w in zip(text, widths):
            d.text((x, 0), ch, font=f, fill=fill)
            x += w + spacing
    else:
        d.text((0, 0), text, font=f, fill=fill)
    return im


def layout_caption(text, size=46, maxw=980):
    """Word images laid out centred in up to two lines. Returns list of (img, x, y), block height."""
    f = ImageFont.truetype(F_SEMI, size)
    words = text.split(' ')
    space = f.getlength(' ')
    lines, cur = [], []
    for w in words:
        trial = ' '.join(cur + [w])
        if cur and f.getlength(trial) > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    lh = int(size * 1.28)
    out = []
    for li, line in enumerate(lines):
        lw = f.getlength(' '.join(line))
        x = (W - lw) / 2
        for w in line:
            out.append((text_img(w, F_SEMI, size, (255, 255, 255, 255)), int(x), li * lh))
            x += f.getlength(w) + space
    return out, len(lines) * lh


def chip_img(label):
    t = text_img(label, F_MONO, 26, (150, 170, 235, 255), spacing=5)
    pw, ph = t.width + 44, 52
    im = Image.new('RGBA', (pw * 3, ph * 3), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([1, 1, pw * 3 - 2, ph * 3 - 2], ph * 3 // 2,
                                         fill=(18, 28, 60, 255), outline=(60, 82, 150, 255), width=5)
    im = im.resize((pw, ph), Image.LANCZOS)
    im.alpha_composite(t, ((pw - t.width) // 2, (ph - t.height) // 2 + 1))
    return im


def blit(dst, img, x, y, alpha=1.0):
    """Alpha-blend an RGBA PIL image (or ndarray) onto uint8 RGB ndarray dst."""
    a = np.asarray(img, np.float32) if not isinstance(img, np.ndarray) else img.astype(np.float32)
    h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4] / 255.0 * alpha
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (reg * (1 - al) + s[..., :3] * al).astype(np.uint8)


# ---------- phone content ----------
class Shots:
    def __init__(self, root):
        self.root, self.cache = root, {}

    def get(self, name):
        if name not in self.cache:
            im = Image.open(os.path.join(self.root, name)).convert('RGB').resize((PW, PH), Image.LANCZOS)
            self.cache[name] = np.asarray(im, np.uint8)
        return self.cache[name]


_BAR_CACHE = {}


def bar_masks(bar):
    """(exclusion mask for page content, alpha for the bar sprite) for a floating bar rect in px."""
    key = tuple(bar['rect']) + (bar['radius'], bar['pad'], bar.get('to_bottom', True))
    if key not in _BAR_CACHE:
        x0, y0, x1, y1 = bar['rect']
        S = 2
        m = Image.new('L', (PW * S, PH * S), 0)
        ImageDraw.Draw(m).rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], bar['radius'] * S, fill=255)
        alpha = np.asarray(m.resize((PW, PH), Image.LANCZOS), np.float32) / 255.0
        pad = bar['pad']
        e = Image.new('L', (PW, PH), 0)
        ImageDraw.Draw(e).rounded_rectangle([x0 - pad, y0 - pad, x1 + pad, PH if bar.get('to_bottom', True) else y1 + pad],
                                            bar['radius'] + pad, fill=255)
        excl = np.asarray(e, np.uint8) > 0
        # sprite alpha includes the bar's soft shadow so it sits on any content
        sh = cv2.GaussianBlur(alpha, (0, 0), 14)
        _BAR_CACHE[key] = (excl, alpha, sh)
    return _BAR_CACHE[key]


def scroll_compose(old, new, delta, p, fixed_top, bar=None):
    """Viewport scroll between two captures of one page (delta = page offset of new minus old, px).
    Page content comes from both captures (new preferred) outside the fixed areas; a full-width top
    header crossfades in place; a floating bar is pasted on top as a fixed sprite."""
    PAGE = np.array([244, 247, 250], np.float32)
    vtop = delta * p
    ys = np.round(vtop + np.arange(PH)).astype(np.int64)
    out = np.empty((PH, PW, 3), np.uint8)
    out[:] = PAGE.astype(np.uint8)
    bars = bar if isinstance(bar, list) else ([bar] if bar else [])
    excl = np.zeros((PH, PW), bool)
    alpha = np.zeros((PH, PW), np.float32)
    shadow = np.zeros((PH, PW), np.float32)
    for b in bars:
        e, a, sh = bar_masks(b)
        excl |= e; alpha = np.maximum(alpha, a); shadow = np.maximum(shadow, sh)
    for cap, rows in ((old, ys), (new, ys - delta)):
        okr = (rows >= fixed_top) & (rows < PH)
        idx = np.where(okr)[0]
        if not len(idx):
            continue
        src = cap[rows[idx]]                     # (k, PW, 3)
        valid = ~excl[rows[idx]]                 # (k, PW)
        dst = out[idx]
        dst[valid] = src[valid]
        out[idx] = dst
    if fixed_top:
        out[:fixed_top] = (old[:fixed_top].astype(np.float32) * (1 - p) + new[:fixed_top].astype(np.float32) * p).astype(np.uint8)
    if bars:
        o = out.astype(np.float32)
        o *= (1 - (shadow * 0.10)[..., None])
        sprite = new.astype(np.float32)
        a = alpha[..., None]
        out = (o * (1 - a) + sprite * a).astype(np.uint8)
    return out


_DELTA_CACHE = {}


def refine_delta(old, new, guess, fixed_top, bar):
    """The pack's scroll offsets can be a few points off; find the offset where the two captures'
    shared page content lines up best (within +-60 px of the guess)."""
    key = (id(old), id(new), guess)
    if key in _DELTA_CACHE:
        return _DELTA_CACHE[key]
    bottom = PH
    bars = bar if isinstance(bar, list) else ([bar] if bar else [])
    for b in bars:
        if b.get('to_bottom', True):
            bottom = min(bottom, b['rect'][1] - b.get('pad', 0))
    go = cv2.cvtColor(old, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gn = cv2.cvtColor(new, cv2.COLOR_RGB2GRAY).astype(np.float32)
    best, bd = guess, None
    for d in range(guess - 60, guess + 61):
        # page row y: old row y, new row y - d; use rows valid in both
        lo = max(fixed_top, fixed_top + d)
        hi = min(bottom, bottom + d)
        if hi - lo < 120:
            continue
        a = go[lo:hi]; b = gn[lo - d:hi - d]
        err = float(np.mean(np.abs(a - b)))
        if bd is None or err < bd:
            bd, best = err, d
    _DELTA_CACHE[key] = best
    return best


def sheet_compose(old, new, p):
    y = int(round(PH * (1 - ease_out(p))))
    out = (old.astype(np.float32) * (1 - 0.35 * p)).astype(np.uint8)
    if y < PH:
        out[y:] = new[:PH - y]
    return out


def sheet_close_compose(old, new, p, sheet_top_pct):
    """A bottom sheet (in old, from sheet_top_pct down) slides away; the screen behind brightens."""
    e = ease(p)
    top = int(sheet_top_pct / 100 * PH)
    out = new.astype(np.float32)
    behind = old[:top].astype(np.float32)
    out[:top] = behind * (1 - e) + out[:top] * e      # scrim lifts
    sheet = old[top:]
    y = top + int(round((PH - top) * e))
    if y < PH:
        out[y:] = sheet[:PH - y]
    return out.astype(np.uint8)


def ring_layers(box, alpha_ring):
    """Dim mask (1 = dimmed) and ring RGBA for a box in % of the screenshot."""
    l, t, w, h = box
    x0, y0 = l / 100 * PW, t / 100 * PH
    x1, y1 = (l + w) / 100 * PW, (t + h) / 100 * PH
    S = 2
    m = Image.new('L', (PW * S, PH * S), 255)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], 22 * S, fill=0)
    dim = np.asarray(m.resize((PW, PH), Image.BILINEAR), np.float32) / 255.0
    r = Image.new('L', (PW * S, PH * S), 0)
    ImageDraw.Draw(r).rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], 22 * S, outline=255, width=4 * S)
    ring = np.asarray(r.resize((PW, PH), Image.BILINEAR), np.float32) / 255.0
    glow = cv2.GaussianBlur(ring, (0, 0), 7) * 0.9
    return dim, ring, glow


# ---------- main ----------
def build_timeline(spec):
    scenes = spec['scenes']
    t = spec.get('intro', 1.6)
    prev = None
    for sc in scenes:
        changes = prev is not None and sc['frame'] != prev['frame']
        sc['trans'] = TRANS if changes else 0.0
        sc['start'] = t
        sc['speech_at'] = t + sc['trans'] + 0.25
        sc['end'] = sc['speech_at'] + sc['speech'] + spec.get('gap', 0.55)
        t = sc['end']
        prev = sc
    spec['outro_start'] = t
    spec['total'] = t + spec.get('outro', 2.6)
    return spec


def render(spec, out_path, preview_times=None):
    shots = Shots(spec['frames_dir'])
    bg = background()
    pmask = rounded_mask(PW, PH, RADIUS)[..., None]
    shadow = shadow_layer()
    base = (bg.astype(np.float32) * (1 - shadow * 0.85)).astype(np.uint8)
    scenes = spec['scenes']
    n = len(scenes)
    # per-scene assets
    for i, sc in enumerate(scenes):
        sc['words'], sc['cap_h'] = layout_caption(sc['caption'])
        sc['chip'] = chip_img(f"{i + 1:02d}/{n:02d} {spec['chip_label']}")
        sc['img'] = shots.get(sc['frame'])
    ring_cache = {}

    def rings(box):
        k = tuple(round(v, 2) for v in box)
        if k not in ring_cache:
            if len(ring_cache) > 6:
                ring_cache.clear()
            ring_cache[k] = ring_layers(box, 1.0)
        return ring_cache[k]

    title_label = text_img(spec['kicker'], F_MONO, 30, (150, 170, 235, 255), spacing=9)
    title = text_img(spec['title'], F_BOLD, 150, (255, 255, 255, 255))
    end_small = text_img(spec.get('next_label', 'NEXT'), F_MONO, 30, (150, 170, 235, 255), spacing=9)
    end_title = layout_caption(spec['next'], size=84, maxw=900)

    def scene_at(t):
        for i in range(n - 1, -1, -1):
            if t >= scenes[i]['start']:
                return i
        return -1

    def frame(t):
        img = base.copy()
        total = spec['total']
        i = scene_at(t)
        # ---- intro / outro cards (screen hidden) ----
        if i < 0 or t >= spec['outro_start']:
            if i < 0:
                p = ease_out(t / 0.6)
                fade = min(1.0, (spec['scenes'][0]['start'] - t) / 0.35)
                a = p * max(0.0, fade)
                cy = int(H * 0.44 + (1 - p) * 30)
                blit(img, title_label, (W - title_label.width) // 2, cy - 130, a)
                blit(img, title, (W - title.width) // 2, cy - 70, a)
                bar = np.zeros((5, 120, 4), np.uint8); bar[..., :3] = BLUE; bar[..., 3] = 255
                blit(img, bar, (W - 120) // 2, cy + 130, a)
                return img
            p = ease_out((t - spec['outro_start']) / 0.6)
            a = p
            cy = int(H * 0.44 + (1 - p) * 30)
            blit(img, end_small, (W - end_small.width) // 2, cy - 110, a)
            words, bh = end_title
            for wimg, x, y in words:
                blit(img, wimg, x, cy - 40 + y, a)
            return img
        sc = scenes[i]
        prev = scenes[i - 1] if i > 0 else None
        local = t - sc['start']
        # ---- phone content ----
        if sc['trans'] and local < sc['trans']:
            p = ease(local / sc['trans'])
            kind = sc.get('enter', 'scroll')
            if kind == 'sheet':
                content = sheet_compose(prev['img'], sc['img'], local / sc['trans'])
            elif kind == 'sheet_close':
                content = sheet_close_compose(prev['img'], sc['img'], local / sc['trans'], sc.get('sheet_top', 40))
            elif kind == 'fade':
                content = (prev['img'].astype(np.float32) * (1 - p) + sc['img'].astype(np.float32) * p).astype(np.uint8)
            else:
                delta = refine_delta(prev['img'], sc['img'], int(round((sc['y'] - prev['y']) * SCALE_PT)),
                                     int(sc.get('fixed_top', 0) * PH / 100), sc.get('bar'))
                content = scroll_compose(prev['img'], sc['img'], delta, p,
                                         int(sc.get('fixed_top', 0) * PH / 100), sc.get('bar'))
            ring_a = 0.0
        else:
            content = sc['img'].copy()
            ring_a = 1.0
        if i == 0 and local < 0.4:
            ring_a = ease(local / 0.4)
        # ring box: glide from previous box when the screenshot is unchanged
        box = sc['box']
        if prev is not None and not sc['trans']:
            g = ease(local / 0.5)
            box = [a + (b - a) * g for a, b in zip(prev['box'], sc['box'])]
        # dim stays on through same-screen scenes; fades for transitions
        dim_amt = 0.42
        if sc['trans']:
            if local < sc['trans']:
                dim_amt *= 0.0
            else:
                dim_amt *= ease((local - sc['trans']) / 0.35)
                ring_a = ease((local - sc['trans']) / 0.35)
        elif i == 0:
            dim_amt *= ring_a
        dim, ring, glow = rings(box)
        c = content.astype(np.float32)
        c *= (1 - dim[..., None] * dim_amt)
        col = np.array(BLUE, np.float32)
        ga = (glow * 0.45 * ring_a)[..., None]
        c = c * (1 - ga) + col * ga
        ra = (ring * ring_a)[..., None]
        c = c * (1 - ra) + col * ra
        # ---- tap ----
        if sc.get('tap') and not (sc['trans'] and local < sc['trans']):
            tt = local - sc['tap_at_local']
            if -0.25 < tt < 0.9 + (0.75 if sc.get('hold') else 0):
                tx, ty = sc['tap'][0] / 100 * PW, sc['tap'][1] / 100 * PH
                yy, xx = np.ogrid[0:PH, 0:PW]
                d = np.sqrt((xx - tx) ** 2 + (yy - ty) ** 2)
                # finger dot: appears, presses (shrinks), lifts
                hold = 0.75 if sc.get('hold') else 0.0
                if hold and 0.12 <= tt < 0.12 + hold:
                    tt = 0.11                      # keep the finger pressed down
                elif hold and tt >= 0.12 + hold:
                    tt -= hold
                if tt < 0:
                    r, a = 40, ease((tt + 0.25) / 0.25) * 0.55
                elif tt < 0.12:
                    r, a = 40 - 8 * ease(tt / 0.12), 0.55
                else:
                    r, a = 32 + 6 * ease((tt - 0.12) / 0.3), 0.55 * (1 - ease((tt - 0.3) / 0.45))
                dot = np.clip((r - d) / 1.5, 0, 1) * a
                rr = 34 + 70 * ease_out(max(0, tt) / 0.7)
                ra2 = max(0.0, 1 - max(0, tt) / 0.7) * 0.8 if tt > 0 else 0
                ring2 = np.clip(1 - np.abs(d - rr) / 2.5, 0, 1) * ra2
                white = np.array([255, 255, 255], np.float32)
                al = np.maximum(dot, ring2)[..., None]
                c = c * (1 - al) + white * al
        content = c.astype(np.uint8)
        # ---- composite phone ----
        reg = img[PY:PY + PH, PX:PX + PW].astype(np.float32)
        img[PY:PY + PH, PX:PX + PW] = (reg * (1 - pmask) + content.astype(np.float32) * pmask).astype(np.uint8)
        # ---- caption block (crossfade, words appear in place) ----
        cy = PY + PH + 24
        def draw_caption(s, a_scene, t_scene):
            chip = s['chip']
            blit(img, chip, (W - chip.width) // 2, cy, a_scene)
            ty0 = cy + chip.height + 14
            for k, (wimg, x, y) in enumerate(s['words']):
                wa = ease((t_scene - 0.15 - 0.07 * k) / 0.18)
                blit(img, wimg, x, ty0 + y, a_scene * wa)
        if prev is not None and local < 0.25:
            draw_caption(prev, 1 - ease(local / 0.25), 99)
        draw_caption(sc, ease((local - 0.2) / 0.2) if prev is not None else 1.0,
                     local - (0.3 if prev is not None else 0.0))
        return img

    spec_total = spec['total']
    if preview_times:
        for k, t in enumerate(preview_times):
            Image.fromarray(frame(t)).save(f"{out_path}.{k:02d}.jpg", quality=85)
        return
    nframes = int(math.ceil(spec_total * FPS))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-']
    if spec.get('audio'):
        cmd += ['-i', spec['audio']]
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    if spec.get('audio'):
        cmd += ['-c:a', 'aac', '-b:a', '160k', '-shortest']
    cmd += [out_path + '.video.mp4' if not spec.get('audio') else out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nframes):
        proc.stdin.write(frame(f / FPS).tobytes())
    proc.stdin.close()
    proc.wait()


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    build_timeline(spec)
    for sc in spec['scenes']:
        sc['tap_at_local'] = sc['trans'] + 0.25 + sc.get('tap_delay', 1.4)
    json.dump({k: v for k, v in spec.items() if k != 'scenes'} | {
        'scenes': [{k: v for k, v in s.items()} for s in spec['scenes']]},
        open(sys.argv[2] + '.timeline.json', 'w'), indent=1, default=str)
    prev = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[3] == '--preview' else None
    render(spec, sys.argv[2], prev)
