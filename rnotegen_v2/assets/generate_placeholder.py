"""
Run this script once to generate a minimal placeholder image for XHS publishing.
Requires Pillow:  pip install Pillow

Usage:
    python generate_placeholder.py
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os

    img = Image.new("RGB", (1080, 1080), color=(245, 245, 245))
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, 1040, 1040], outline=(200, 200, 200), width=4)
    draw.text((540, 520), "内容配图", fill=(180, 180, 180), anchor="mm")

    out_path = os.path.join(os.path.dirname(__file__), "placeholder.jpg")
    img.save(out_path, "JPEG", quality=85)
    print(f"Placeholder image saved to: {out_path}")

except ImportError:
    print("Pillow not installed. Run: pip install Pillow")
    print("Or manually place any JPEG image at assets/placeholder.jpg")
