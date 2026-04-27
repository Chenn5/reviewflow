#!/usr/bin/env python3
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "Design"
RESOURCES = ROOT / "Sources" / "ReviewFlowMac" / "Resources"
APPICON = RESOURCES / "Assets.xcassets" / "AppIcon.appiconset"
IMAGESET = RESOURCES / "Assets.xcassets" / "ReviewFlowIcon.imageset"
ICONSET = DESIGN / "ReviewFlowAppIcon.iconset"

MASTER = DESIGN / "ReviewFlowMacIconMaster.png"
PREVIEW_ICON = DESIGN / "ReviewFlowMacIconPreviewIcon.png"
PREVIEW = DESIGN / "ReviewFlowMacIconPreview.png"
ICNS = RESOURCES / "ReviewFlowAppIcon.icns"

SIZES = {
    "icon_16x16.png": 16,
    "icon_16x16@2x.png": 32,
    "icon_32x32.png": 32,
    "icon_32x32@2x.png": 64,
    "icon_128x128.png": 128,
    "icon_128x128@2x.png": 256,
    "icon_256x256.png": 256,
    "icon_256x256@2x.png": 512,
    "icon_512x512.png": 512,
    "icon_512x512@2x.png": 1024,
}


def lerp(a: int, b: int, t: float) -> int:
    return round(a + (b - a) * t)


def gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    width, height = size
    img = Image.new("RGBA", size)
    pixels = []
    for y in range(height):
        t = y / max(1, height - 1)
        pixels.extend((lerp(top[0], bottom[0], t), lerp(top[1], bottom[1], t), lerp(top[2], bottom[2], t), 255) for _ in range(width))
    img.putdata(pixels)
    return img


def rounded_mask(size: tuple[int, int], rect: tuple[int, int, int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(rect, radius=radius, fill=255)
    return mask


def cubic(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 72,
) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        points.append((x, y))
    return points


def rounded_line(draw: ImageDraw.ImageDraw, points: list[tuple[float, float]], fill: tuple[int, int, int, int], width: int) -> None:
    pts = [(round(x), round(y)) for x, y in points]
    draw.line(pts, fill=fill, width=width, joint="curve")
    radius = width // 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)


def draw_reviewflow_mark(size: int) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    scale = size / 1024

    def pt(x: float, y: float) -> tuple[float, float]:
        return (x * scale, y * scale)

    mark_shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(mark_shadow)
    mark_draw = ImageDraw.Draw(layer)

    teal = (24, 188, 174, 255)
    blue = (55, 132, 246, 255)
    coral = (255, 116, 84, 255)
    violet = (116, 92, 255, 255)
    paper = (255, 255, 252, 255)
    ink_shadow = (20, 28, 42, 70)

    stroke = round(96 * scale)
    thin = round(16 * scale)

    vertical = [pt(346, 704), pt(346, 296)]
    bowl = cubic(pt(346, 302), pt(454, 190), pt(696, 230), pt(702, 405), 64)
    bowl += cubic(pt(702, 405), pt(706, 544), pt(486, 552), pt(346, 466), 64)[1:]
    leg = [pt(478, 505), pt(696, 718)]

    for path in (vertical, bowl, leg):
        rounded_line(shadow_draw, [(x + 10 * scale, y + 13 * scale) for x, y in path], ink_shadow, stroke)
    mark_shadow = mark_shadow.filter(ImageFilter.GaussianBlur(round(12 * scale)))
    layer.alpha_composite(mark_shadow)

    rounded_line(mark_draw, vertical, teal, stroke)
    rounded_line(mark_draw, bowl, blue, stroke)
    rounded_line(mark_draw, leg, coral, stroke)

    flow = [pt(292, 668), pt(414, 626), pt(535, 675)]
    rounded_line(mark_draw, flow, violet, thin)
    node_radius = round(21 * scale)
    node_inner = round(11 * scale)
    for (x, y), color in zip(flow, (teal, blue, coral)):
        mark_draw.ellipse((x - node_radius, y - node_radius, x + node_radius, y + node_radius), fill=paper)
        mark_draw.ellipse((x - node_inner, y - node_inner, x + node_inner, y + node_inner), fill=color)

    return layer


def make_icon_artwork(size: int = 1024) -> Image.Image:
    work = size * 3
    s = work / 1024

    canvas = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    rect = tuple(round(v * s) for v in (70, 70, 954, 954))
    radius = round(214 * s)
    mask = rounded_mask((work, work), rect, radius)

    shadow = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    shadow_alpha = mask.filter(ImageFilter.GaussianBlur(round(30 * s)))
    shadow_alpha = shadow_alpha.point(lambda p: p * 86 // 255)
    shadow_layer = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    shadow_layer.putalpha(shadow_alpha)
    shadow.alpha_composite(shadow_layer, (0, round(22 * s)))
    canvas.alpha_composite(shadow)

    base = gradient((work, work), (255, 255, 252), (242, 245, 249))
    base_masked = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    base_masked.paste(base, (0, 0), mask)
    canvas.alpha_composite(base_masked)

    glow = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse((round(96 * s), round(80 * s), round(620 * s), round(554 * s)), fill=(24, 188, 174, 22))
    glow_draw.ellipse((round(420 * s), round(120 * s), round(960 * s), round(620 * s)), fill=(55, 132, 246, 18))
    glow_draw.ellipse((round(448 * s), round(518 * s), round(984 * s), round(990 * s)), fill=(255, 116, 84, 18))
    glow = glow.filter(ImageFilter.GaussianBlur(round(90 * s)))
    glow_masked = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    glow_masked.paste(glow, (0, 0), mask)
    canvas.alpha_composite(glow_masked)

    border = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    border_draw = ImageDraw.Draw(border)
    border_draw.rounded_rectangle(rect, radius=radius, outline=(255, 255, 255, 190), width=round(3.0 * s))
    border_draw.rounded_rectangle(rect, radius=radius, outline=(197, 205, 217, 86), width=round(1.5 * s))
    border_draw.rounded_rectangle(tuple(round(v * s) for v in (92, 92, 932, 932)), radius=round(184 * s), outline=(255, 255, 255, 125), width=round(1.5 * s))
    canvas.alpha_composite(border)

    canvas.alpha_composite(draw_reviewflow_mark(work))
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def make_icon(size: int = 1024) -> Image.Image:
    artwork = make_icon_artwork(size)
    visual_size = round(size * 0.90)
    inset = (size - visual_size) // 2
    icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    icon.alpha_composite(artwork.resize((visual_size, visual_size), Image.Resampling.LANCZOS), (inset, inset))
    return icon


def drop_shadow(icon: Image.Image, radius: int, offset: tuple[int, int], opacity: int) -> Image.Image:
    shadow = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    alpha = icon.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
    alpha = alpha.point(lambda p: p * opacity // 255)
    shadow_layer = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    shadow_layer.putalpha(alpha)
    shadow.alpha_composite(shadow_layer, offset)
    out = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    out.alpha_composite(shadow)
    out.alpha_composite(icon)
    return out


def paste_center(canvas: Image.Image, image: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    fitted = image.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
    canvas.alpha_composite(fitted, (x0, y0))


def make_preview(master: Image.Image) -> Image.Image:
    preview = Image.new("RGBA", (1400, 900), (0, 0, 0, 0))
    preview.alpha_composite(gradient((1400, 900), (245, 246, 247), (226, 237, 234)))

    bg_draw = ImageDraw.Draw(preview)
    bg_draw.ellipse((-120, 620, 500, 1080), fill=(68, 218, 202, 22))
    bg_draw.ellipse((890, 560, 1510, 1050), fill=(246, 223, 159, 24))
    bg_draw.ellipse((660, -220, 1300, 280), fill=(152, 182, 255, 14))
    preview = preview.filter(ImageFilter.GaussianBlur(14))

    panel = Image.new("RGBA", preview.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(panel)
    for rect in [(96, 96, 744, 808), (778, 150, 1258, 508), (844, 548, 1212, 752)]:
        draw.rounded_rectangle(rect, radius=50, fill=(255, 255, 255, 218), outline=(255, 255, 255, 235), width=1)
    preview.alpha_composite(panel)

    paste_center(preview, drop_shadow(master.resize((560, 560), Image.Resampling.LANCZOS), 24, (0, 18), 96), (140, 184, 700, 744))
    paste_center(preview, drop_shadow(master.resize((220, 220), Image.Resampling.LANCZOS), 18, (0, 12), 82), (908, 218, 1128, 438))
    paste_center(preview, drop_shadow(master.resize((100, 100), Image.Resampling.LANCZOS), 10, (0, 7), 70), (940, 596, 1040, 696))
    paste_center(preview, drop_shadow(master.resize((52, 52), Image.Resampling.LANCZOS), 5, (0, 4), 64), (1108, 620, 1160, 672))
    return preview.convert("RGB")


def save_icon_family(master: Image.Image) -> None:
    ICONSET.mkdir(parents=True, exist_ok=True)
    APPICON.mkdir(parents=True, exist_ok=True)
    IMAGESET.mkdir(parents=True, exist_ok=True)

    master.save(MASTER)
    master.resize((512, 512), Image.Resampling.LANCZOS).save(PREVIEW_ICON)
    master.save(IMAGESET / "ReviewFlowIcon.png")

    for filename, size in SIZES.items():
        icon = master.resize((size, size), Image.Resampling.LANCZOS)
        icon.save(ICONSET / filename)
        icon.save(APPICON / filename)

    if shutil.which("iconutil"):
        subprocess.run(["iconutil", "-c", "icns", str(ICONSET), "-o", str(ICNS)], check=True)


def main() -> None:
    master = make_icon()
    save_icon_family(master)
    make_preview(master).save(PREVIEW, quality=95)


if __name__ == "__main__":
    main()
