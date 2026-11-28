"""Render the three 1080x1920 end cards in the omni-syndicate brand (obsidian, white, #00F0FF, star crest)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent
CREST = BASE.parent / "omni-syndicate" / "brand" / "crest_512.png"
W, H = 1080, 1920
CYAN = (0, 240, 255)

CARDS = {
    "end_ad1.png": ("COMMERCIALS WITHOUT THE AGENCY", "ONE LAPTOP  ·  NO CREW  ·  NO $10,000 INVOICE"),
    "end_ad2.png": ("A FACELESS CHANNEL EMPIRE", "AI AVATARS  ·  AI VOICES  ·  AVATARITY STUDIO"),
    "end_ad3.png": ("STUDIO = ONE LAPTOP", "ONE PROMPT  ·  NO CREW  ·  NO CAMERAS"),
}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / name), size)


def centered(d: ImageDraw.ImageDraw, y: int, text: str, f: ImageFont.FreeTypeFont, fill: tuple) -> None:
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), text, font=f, fill=fill)


def main() -> None:
    crest = Image.open(CREST).convert("RGBA").resize((300, 300), Image.LANCZOS)
    for name, (line1, line2) in CARDS.items():
        img = Image.new("RGB", (W, H), (5, 7, 10))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W // 2 - 330, 560, W // 2 + 330, 1220], fill=(0, 120, 140, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(120))
        img.paste(glow, (0, 0), glow)
        img.paste(crest, ((W - 300) // 2, 620), crest)
        d = ImageDraw.Draw(img)
        centered(d, 1010, "AVATARITY", font("segoeuib.ttf", 92), (255, 255, 255))
        centered(d, 1150, line1, font("segoeuib.ttf", 50), CYAN)
        centered(d, 1225, line2, font("segoeui.ttf", 34), (205, 214, 224))
        centered(d, 1330, "avatarity.dev", font("segoeuib.ttf", 46), (255, 255, 255))
        img.save(BASE / "brand" / name)
        print("wrote", name)


if __name__ == "__main__":
    main()
