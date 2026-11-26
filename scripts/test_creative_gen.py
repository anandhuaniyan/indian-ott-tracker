import os
import sys
import urllib.request
import io
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')

from social_automation.providers.gemini import render_templated_image

os.makedirs("media/test_output", exist_ok=True)

# Test with movie 45641 (From Up on Poppy Hill)
# Download poster if needed
poster_url = "https://image.tmdb.org/t/p/w780/rFqPtU47n82U2YQJb2Yd3w40vQY.jpg"
# Or load from TMDB
req = urllib.request.Request("https://image.tmdb.org/t/p/w780/bB4kH871V3Hn0q2k4oN9u1qV24N.jpg", headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        im = Image.open(io.BytesIO(resp.read()))
        ig_path = "media/test_output/test_ig.jpg"
        pin_path = "media/test_output/test_pin.jpg"
        
        render_templated_image(im, os.path.abspath(ig_path), 1080, 1350, "Japanese", "2011", "Animation, Drama", "Now Streaming on Netflix")
        render_templated_image(im, os.path.abspath(pin_path), 1000, 1500, "Japanese", "2011", "Animation, Drama", "Now Streaming on Netflix")
        print("Success rendering templated images!")
except Exception as e:
    print("Error:", e)
