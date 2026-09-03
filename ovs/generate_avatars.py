"""One-off helper to generate simple initials-based avatar images for the
demo voters and candidates. These are synthetic graphics, not photographs
of real people, used purely as placeholder imagery for this demo project.
"""
from PIL import Image, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))

VOTERS = [
    ("voter1.jpg", "Aarav Sharma", "#5B5FEF"),
    ("voter2.jpg", "Priya Reddy", "#8B5CF6"),
    ("voter3.jpg", "Meera Iyer", "#06B6D4"),
    ("voter4.jpg", "Kabir Nandan", "#16A34A"),
    ("voter5.jpg", "Ananya Rao", "#F59E0B"),
]

CANDIDATES = [
    ("candidate1.jpg", "Ravi Kumar Verma", "#4C4FE0"),
    ("candidate2.jpg", "Sunita Devi Patel", "#0EA5A4"),
    ("candidate3.jpg", "Arjun Mehta", "#8B5CF6"),
    ("candidate4.jpg", "Lakshmi Narayan", "#16A34A"),
]


def initials(name):
    parts = name.split()
    return (parts[0][0] + parts[-1][0]).upper()


def make_avatar(path, name, color_hex, size=300):
    img = Image.new("RGB", (size, size), color_hex)
    draw = ImageDraw.Draw(img)
    # subtle darker circle background
    draw.ellipse([10, 10, size - 10, size - 10], fill=color_hex)
    txt = initials(name)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size // 3)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), txt, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), txt, fill="white", font=font)
    img.save(path, "JPEG", quality=88)


for fname, name, color in VOTERS:
    make_avatar(os.path.join(BASE, "static", "images", "voters", fname), name, color)

for fname, name, color in CANDIDATES:
    make_avatar(os.path.join(BASE, "static", "images", "candidates", fname), name, color)

print("Avatars generated.")
