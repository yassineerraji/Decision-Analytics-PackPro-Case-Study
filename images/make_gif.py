"""Animate the two plans of Stage_2.ipynb. Run it from the root of the repository."""
import contextlib
import io
import os

import matplotlib
import nbformat
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# The notebook is the only source of numbers
matplotlib.use("Agg")
root, nb = os.getcwd(), {}
os.chdir("PackPro/Final_Submission")
code = [c.source for c in nbformat.read("Stage_2.ipynb", 4).cells if c.cell_type == "code"]
with contextlib.redirect_stdout(io.StringIO()):
    exec("\n".join(code), nb)
os.chdir(root)
clients, sites, loyal, demand = nb["clients"], nb["sites"], nb["loyal"], nb["demand2"]
plans = []
for opened, assigned in ((nb["opened1"], nb["assigned1"]), (nb["opened2"], nb["assigned2"])):
    plans.append({
        "opened": opened, "store": np.where(assigned.any(axis=1), assigned.argmax(axis=1), -1),
        "cost": nb["cost"][opened].sum(), "clients": assigned.sum(), "units": demand[assigned].sum(),
    })
card = loyal[np.arange(len(clients)), np.where(plans[1]["store"] < 0, 0, plans[1]["store"])]

# Look
S, W, H, FPS = 2, 1000, 560, 14
CARTON, SHEET, STREET, INK, SOFT = "#cda475", "#fcfaf6", "#eee7dc", "#2b2622", "#8b8178"
KRAFT, TAPE, EDGE, PINK, BLUE, STAMP = "#b8702e", "#e3bd8b", "#7d4a1b", "#c2457a", "#0b7fa8", "#b3261e"
FONTS = "/System/Library/Fonts/Supplemental/"


def font(name, size, index=0):
    try:
        return ImageFont.truetype(FONTS + name, size * S, index=index)
    except OSError:
        return ImageFont.load_default(size * S)


TITLE, BIG, TEXT = font("Rockwell.ttc", 30), font("Trebuchet MS Bold.ttf", 23), font("Trebuchet MS.ttf", 16)
SMALL, TAG = font("Trebuchet MS Bold.ttf", 10), font("Trebuchet MS Bold.ttf", 12)
NAMES = font("Trebuchet MS Bold.ttf", 19)
mix = lambda a, b, t: tuple(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
ramp = lambda t, start, length: float(np.clip((t - start) / length, 0, 1))
ease = lambda u: 1 - (1 - u) ** 3
bounce = lambda u: 0 if u <= 0 else 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
place = lambda x, y: (54 + 4.52 * x, 506 - 4.52 * y)


def route(i, j, start, end):
    """Piece of the street route from store j to client i, between two shares of its length."""
    (cx, cy), (sx, sy) = place(clients.x[i], clients.y[i]), place(sites.x[j], sites.y[j])
    up, side = abs(cy - sy), abs(cx - sx)
    at = lambda d: (sx, sy + np.sign(cy - sy) * d) if d <= up else (sx + np.sign(cx - sx) * (d - up), cy)
    a, b = start * (up + side), end * (up + side)
    return [at(a)] + ([(sx, cy)] if a < up < b else []) + [at(b)]


def frame(t):
    im = Image.new("RGB", (W * S, H * S), CARTON)
    d = ImageDraw.Draw(im)
    box = lambda x0, y0, x1, y1, **k: d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], **k)
    line = lambda pts, fill, w: d.line([(x * S, y * S) for x, y in pts], fill=fill, width=round(w * S))
    dot = lambda x, y, r, **k: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], **k)
    text = lambda x, y, s, f, fill=INK, anchor="la": d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)

    # Cardboard, map and shipping label
    for y in range(0, H, 8):
        line([(0, y), (W, y)], "#c99f6f", 1)
    box(28, 28, 540, 540, fill="#b48b5c"), box(568, 28, 980, 540, fill="#b48b5c")
    box(24, 24, 536, 536, fill=SHEET), box(564, 24, 976, 536, fill=SHEET)
    for g in range(0, 101, 10):
        line([place(g, -4), place(g, 104)], STREET, 1), line([place(-4, g), place(104, g)], STREET, 1)
    for x in (280, 770):
        box(x - 45, 12, x + 45, 34, fill=TAPE)

    # Which plan is on the map
    change = t >= T_MOVE
    plan, old = plans[change], plans[0]
    grow = ease(ramp(t, T_MOVE + 0.9, 1.3)) if change else ease(ramp(t, T_ONE + 0.5, 1.4))
    shrink = 1 - ease(ramp(t, T_MOVE, 0.7))
    for i in range(len(clients)):
        color = mix("#cfc6ba", [BLUE, PINK][card[i]], 0.45 * ramp(t, T_TWO + clients.x[i] / 100, 0.4))
        j, k = plan["store"][i], old["store"][i]
        if change and j == k and j >= 0:
            line(route(i, j, 0, 1), color, 1.3)
            continue
        if change and k >= 0 and shrink > 0:
            line(route(i, k, 0, shrink), color, 1.3)
        if j >= 0 and grow > 0:
            line(route(i, j, 0, grow), color, 1.3)

    # Sites, stores as boxes, and boxes on their way
    for j in range(len(sites)):
        x, y = place(sites.x[j], sites.y[j])
        box(x - 6, y - 6, x + 6, y + 6, fill=SHEET, outline="#b9aea1", width=S)
    if t > T_STAMP:
        for i, j in enumerate(plan["store"]):
            if j >= 0:
                (x, y), = route(i, j, 0, (t - T_STAMP) / 2.4 % 1)[-1:]
                box(x - 2.6, y - 2.6, x + 2.6, y + 2.6, fill=KRAFT)
    for i in range(len(clients)):
        pop = bounce(ramp(t, clients.x[i] / 130, 0.4))
        x, y = place(clients.x[i], clients.y[i])
        color = mix("#6f665e", [BLUE, PINK][card[i]], ramp(t, T_TWO + clients.x[i] / 100, 0.4))
        out = plan["store"][i] < 0 and t > T_ONE + 1
        dot(x, y, 4.2 * pop, fill=SHEET if out else color, outline=color, width=S)
    for j in range(len(sites)):
        was, now = old["opened"][j], plans[1]["opened"][j]
        land, leave = bounce(ramp(t, T_ONE + 0.04 * j, 0.5)), ease(ramp(t, T_MOVE, 0.6))
        arrive = bounce(ramp(t, T_MOVE + 0.6 + 0.04 * j, 0.5))
        size = land * (1 if now.any() else 1 - leave) if was.any() else arrive * now.any()
        if size > 0.15:
            r = size * (17 if was[1] and not now.any() else 12)
            x, y = place(sites.x[j], sites.y[j])
            box(x - r, y - r, x + r, y + r, fill=KRAFT, outline=EDGE, width=S)
            box(x - r * 0.22, y - r + 1, x + r * 0.22, y + r - 1, fill=TAPE)
            if size > 0.7:
                d.text((x * S, (y - r - 4) * S), sites.site_id[j], font=TAG, fill=INK, anchor="mb", stroke_width=3 * S, stroke_fill=SHEET)

    # Shipping label
    text(588, 52, "PACKPRO", TITLE), text(588, 88, "PACKAGING, DELIVERED TO THE RIGHT ADDRESS", SMALL, SOFT)
    for n, w in enumerate([3, 1, 2, 1, 1, 3, 2, 1, 3, 1, 1, 2, 3, 1, 2]):
        box(860 + 6 * n, 54, 860 + 6 * n + w, 84, fill=INK)
    line([(588, 112), (952, 112)], INK, 3)
    if t < T_ONE:
        head, sub = "Ship to Rivemont", ["150 clients, 12 possible addresses", "and €1,100,000 to spend."]
    elif t < T_TWO:
        head, sub = "Stage 1", ["One demand model for every client."]
    elif t < T_MOVE:
        head, sub = "Stage 2", ["Loyal clients are happy to travel.", "The others buy close to home."]
    else:
        head, sub = "Stage 2", ["So we open near the clients", "who would not travel."]
    text(588, 130, head, TITLE)
    for n, row in enumerate(sub):
        text(588, 172 + 22 * n, row, TEXT)
    line([(588, 228), (952, 228)], "#d9d0c4", 1.5)

    first, second = ease(ramp(t, T_ONE + 0.3, 1.5)), ease(ramp(t, T_MOVE + 0.7, 1.4))
    value = lambda key: plans[0][key] * first + (plans[1][key] - plans[0][key]) * second
    names = sites.site_id[plan["opened"].any(axis=1)] if t > T_ONE + 0.3 else []
    fields = [("STORES", " ".join(names)), ("OPENING COST", f"€{value('cost'):,.0f}"),
              ("CLIENTS SERVED", f"{value('clients'):.0f} of 150"), ("UNITS A WEEK", f"{value('units'):,.0f}")]
    for n, (name, shown) in enumerate(fields):
        x, y = 588 + 196 * (n % 2), 244 + 72 * (n // 2)
        text(x, y, name, SMALL, SOFT), text(x, y + 16, shown, BIG if n else NAMES)
    line([(588, 390), (952, 390)], "#d9d0c4", 1.5)
    if t > T_TWO:
        dot(594, 512, 5, fill=PINK), text(606, 512, "Loyal client", TEXT, INK, "lm")
        dot(722, 512, 5, fill=BLUE), text(734, 512, "Other client", TEXT, INK, "lm")

    # The stamp
    if t < T_STAMP + 0.1:
        d.rounded_rectangle([605 * S, 405 * S, 935 * S, 485 * S], 8 * S, outline="#e4dbcf", width=2 * S)
        text(770, 445, "STAMP THE BEST PLAN HERE", SMALL, "#c9beb0", "mm")
    hit = ramp(t, T_STAMP, 0.25)
    if hit > 0:
        seal = Image.new("RGBA", (330 * S, 84 * S))
        s = ImageDraw.Draw(seal)
        s.rounded_rectangle([3 * S, 3 * S, 327 * S, 81 * S], 8 * S, outline=STAMP, width=3 * S)
        gain, saved = plans[1]["units"] - plans[0]["units"], plans[0]["cost"] - plans[1]["cost"]
        s.text((165 * S, 28 * S), f"+{gain:.0f} UNITS A WEEK", font=BIG, fill=STAMP, anchor="mm")
        s.text((165 * S, 57 * S), f"€{saved:,} SAVED", font=BIG, fill=STAMP, anchor="mm")
        zoom = 1.7 - 0.7 * hit
        seal = seal.resize((round(seal.width * zoom), round(seal.height * zoom))).rotate(5, expand=True, resample=Image.BICUBIC)
        seal.putalpha(seal.getchannel("A").point(lambda a: round(a * hit)))
        im.paste(seal, (round(770 * S - seal.width / 2), round(443 * S - seal.height / 2)), seal)
    return im.resize((W, H), Image.LANCZOS)


T_ONE, T_TWO, T_MOVE, T_STAMP, T_END = 1.8, 4.8, 7.6, 10.2, 14.4
if __name__ == "__main__":
    story = [frame(n / FPS) for n in range(round(T_END * FPS))]
    fade = [Image.blend(story[-1], story[0], u) for u in (0.2, 0.4, 0.6, 0.8)]
    frames = [story[-1]] * 8 + fade + story  # the first frame is the result, for readers who disable animations

    samples = np.vstack([np.asarray(frame(s)) for s in (T_TWO - 0.1, T_MOVE - 0.1, T_END)])
    palette = Image.fromarray(samples).quantize(127, dither=Image.Dither.NONE, kmeans=3)
    stills = [np.asarray(f.quantize(palette=palette, dither=Image.Dither.NONE)) for f in frames]
    images = []
    for n, still in enumerate(stills):  # pixels that do not change are transparent, which keeps the file small
        image = Image.fromarray(still if n == 0 else np.where(still == stills[n - 1], 127, still).astype("uint8"), "P")
        image.putpalette(palette.getpalette()[:381] + [255, 0, 255])
        image.info["transparency"] = 127
        images.append(image)
    images[0].save("images/rivemont.gif", save_all=True, append_images=images[1:], duration=1000 // FPS, loop=0, disposal=1, optimize=False)
