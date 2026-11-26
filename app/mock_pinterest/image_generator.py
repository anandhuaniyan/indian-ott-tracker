"""1000x1500 Mock Pinterest image generator using Pillow."""

from __future__ import annotations

import logging
import math
from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from app.mock_pinterest.config import MockPinterestConfig, DEFAULT_CONFIG
from app.mock_pinterest.models import MockMovie, PinType

logger = logging.getLogger(__name__)

# Badges and theme colors
BADGE_STYLES = {
    PinType.NOW_STREAMING: {"label": "NOW STREAMING", "bg": (0, 180, 90), "fg": (255, 255, 255)},
    PinType.OTT_RELEASE: {"label": "OTT RELEASE", "bg": (0, 130, 240), "fg": (255, 255, 255)},
    PinType.COMING_SOON: {"label": "COMING SOON", "bg": (240, 130, 0), "fg": (255, 255, 255)},
    PinType.MOVIE_DISCOVERY: {"label": "ANNOUNCEMENT", "bg": (140, 70, 240), "fg": (255, 255, 255)},
    PinType.HIGHLY_RATED: {"label": "HIGHLY RATED", "bg": (0, 170, 170), "fg": (255, 255, 255)},
    PinType.THIS_WEEK_ON_OTT: {"label": "THIS WEEK ON OTT", "bg": (230, 60, 60), "fg": (255, 255, 255)},
}

LANGUAGE_NAMES = {
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "kn": "Kannada",
    "en": "English",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
}


def _get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Attempt to load system fonts, fallback safely to default font."""
    font_candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in font_candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


class MockPinImageGenerator:
    """Generates 1000x1500 mock Pinterest promotional images."""

    def __init__(self, config: MockPinterestConfig = DEFAULT_CONFIG) -> None:
        self.config = config
        self.width = config.image_width    # 1000
        self.height = config.image_height  # 1500
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _draw_vertical_gradient(self, img: Image.Image, top_color: tuple, bottom_color: tuple) -> None:
        """Draw smooth vertical background gradient."""
        draw = ImageDraw.Draw(img)
        w, h = img.size
        for y in range(h):
            ratio = y / float(h)
            r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
            g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
            b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
            draw.line([(0, y), (w, y)], fill=(r, g, b))

    def _draw_rounded_rect(
        self,
        draw: ImageDraw.ImageDraw,
        box: tuple[int, int, int, int],
        radius: int,
        fill: tuple,
        outline: tuple | None = None,
        width: int = 1,
    ) -> None:
        """Helper to draw rounded rectangle."""
        draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

    def generate(
        self,
        movie: MockMovie,
        pin_type: PinType = PinType.NOW_STREAMING,
        filename: str | None = None,
        artwork_image: Image.Image | None = None,
    ) -> tuple[str, int, int]:
        """Generate a 1000x1500 image for a movie and save it.
        
        Supports passing an AI-generated artwork_image to composite into the central card.
        
        Returns:
            (saved_file_path, width, height)
        """
        # Canvas creation
        img = Image.new("RGB", (self.width, self.height), color=(15, 15, 25))
        self._draw_vertical_gradient(img, (22, 20, 38), (10, 10, 18))

        draw = ImageDraw.Draw(img)

        # ── 1. Top Header: OTTTracker Branding ────────────────────────────────
        brand_font = _get_font(28, bold=True)
        draw.text((60, 50), "OTTTRACKER", fill=(0, 160, 255), font=brand_font)
        draw.text((250, 50), ".IN", fill=(200, 220, 255), font=brand_font)

        badge_info = BADGE_STYLES.get(pin_type, BADGE_STYLES[PinType.NOW_STREAMING])
        badge_text = badge_info["label"]
        badge_font = _get_font(20, bold=True)
        
        # Draw badge pill at top right
        badge_w = 260
        badge_h = 44
        badge_x = self.width - 60 - badge_w
        badge_y = 44
        self._draw_rounded_rect(
            draw,
            (badge_x, badge_y, badge_x + badge_w, badge_y + badge_h),
            radius=12,
            fill=badge_info["bg"],
        )
        # Center badge text inside pill
        draw.text((badge_x + 20, badge_y + 10), badge_text, fill=badge_info["fg"], font=badge_font)

        # ── 2. Decorative Center Card (Simulated Movie Poster Art) ───────────
        lang_str = LANGUAGE_NAMES.get(movie.original_language, movie.original_language.upper())
        card_margin_x = 70
        card_y1 = 120
        card_w = self.width - (card_margin_x * 2)  # 860
        card_h = 880
        card_y2 = card_y1 + card_h

        # Card shadow & background
        self._draw_rounded_rect(
            draw,
            (card_margin_x, card_y1, card_margin_x + card_w, card_y2),
            radius=24,
            fill=(26, 26, 44),
            outline=(55, 55, 80),
            width=2,
        )

        # If AI or custom artwork is provided, composite it inside the card
        if artwork_image:
            art_w = card_w - 12
            art_h = card_h - 12
            resized_art = artwork_image.resize((art_w, art_h), Image.Resampling.LANCZOS)
            
            # Apply rounded corner mask matching the card border
            card_mask = Image.new("L", (art_w, art_h), 0)
            mask_draw = ImageDraw.Draw(card_mask)
            mask_draw.rounded_rectangle((0, 0, art_w, art_h), radius=20, fill=255)
            
            # True RGBA gradient vignette overlay for typography contrast
            overlay_h = 280
            gradient_overlay = Image.new("RGBA", (art_w, overlay_h), (0, 0, 0, 0))
            grad_draw = ImageDraw.Draw(gradient_overlay)
            for i in range(overlay_h):
                alpha = int(230 * ((i / overlay_h) ** 1.5))
                grad_draw.line([(0, i), (art_w, i)], fill=(10, 10, 18, alpha))
            
            # Composite vignette onto resized artwork
            resized_art_rgba = resized_art.convert("RGBA")
            resized_art_rgba.paste(gradient_overlay, (0, art_h - overlay_h), mask=gradient_overlay)
            
            # Paste into canvas with rounded corner mask
            img.paste(resized_art_rgba.convert("RGB"), (card_margin_x + 6, card_y1 + 6), mask=card_mask)
            
            # Recreate draw context after paste
            draw = ImageDraw.Draw(img)
            # Re-draw border
            self._draw_rounded_rect(
                draw,
                (card_margin_x, card_y1, card_margin_x + card_w, card_y2),
                radius=24,
                fill=None,
                outline=(55, 55, 80),
                width=2,
            )

            # Transparent disclaimer pill indicating genre-inspired conceptual artwork (not official poster)
            self._draw_rounded_rect(
                draw,
                (card_margin_x + 20, card_y1 + 18, card_margin_x + 235, card_y1 + 46),
                radius=8,
                fill=(12, 12, 20),
                outline=(60, 60, 85),
                width=1,
            )
            draw.text(
                (card_margin_x + 28, card_y1 + 24),
                "GENRE CONCEPT ART",
                fill=(190, 205, 235),
                font=_get_font(13, bold=True),
            )
        else:
            # Draw artistic mock geometric canvas inside card
            art_y1 = card_y1 + 10
            art_y2 = card_y2 - 10
            art_x1 = card_margin_x + 10
            art_x2 = card_margin_x + card_w - 10
            
            # Subtle internal framing pattern
            for step in range(6):
                inset = step * 18
                alpha_val = max(10, 30 - step * 4)
                self._draw_rounded_rect(
                    draw,
                    (art_x1 + inset, art_y1 + inset, art_x2 - inset, art_y2 - inset),
                    radius=18,
                    fill=None,
                    outline=(alpha_val + 20, alpha_val + 25, alpha_val + 50),
                    width=1,
                )

            # Film reel / play symbol mock
            play_cx = self.width // 2
            play_cy = card_y1 + 340
            self._draw_rounded_rect(
                draw,
                (play_cx - 60, play_cy - 60, play_cx + 60, play_cy + 60),
                radius=60,
                fill=(0, 130, 240, 180),
                outline=(255, 255, 255),
                width=3,
            )
            draw.polygon(
                [(play_cx - 15, play_cy - 25), (play_cx + 25, play_cy), (play_cx - 15, play_cy + 25)],
                fill=(255, 255, 255),
            )

            # Language banner inside artwork
            lang_str = LANGUAGE_NAMES.get(movie.original_language, movie.original_language.upper())
            draw.text((play_cx - 100, play_cy + 100), f"★ {lang_str.upper()} CINEMA ★", fill=(255, 215, 0), font=_get_font(24, bold=True))

        # Title block overlay at lower card with adaptive sizing & drop shadow
        title_len = len(movie.title)
        if title_len > 32:
            font_sz = 38
            wrap_w = 28
            line_h = 46
            base_y = card_y2 - 165
        elif title_len > 20:
            font_sz = 44
            wrap_w = 24
            line_h = 52
            base_y = card_y2 - 175
        else:
            font_sz = 52
            wrap_w = 20
            line_h = 60
            base_y = card_y2 - 180

        art_title_font = _get_font(font_sz, bold=True)
        title_lines = wrap(movie.title, width=wrap_w)[:2]
        cur_y = base_y
        for line in title_lines:
            draw.text((card_margin_x + 42, cur_y + 2), line, fill=(0, 0, 0), font=art_title_font)
            draw.text((card_margin_x + 40, cur_y), line, fill=(255, 255, 255), font=art_title_font)
            cur_y += line_h

        # ── 3. Metadata Section ───────────────────────────────────────────────
        meta_y = card_y2 + 35
        
        # Language & Year pill
        year = movie.get_year()
        info_pill_text = f"{lang_str} • {year}"
        pill_w = 260
        pill_h = 44
        self._draw_rounded_rect(
            draw,
            (card_margin_x, meta_y, card_margin_x + pill_w, meta_y + pill_h),
            radius=12,
            fill=(40, 40, 65),
            outline=(70, 70, 100),
            width=1,
        )
        draw.text((card_margin_x + 20, meta_y + 10), info_pill_text, fill=(220, 230, 255), font=_get_font(20, bold=True))

        # Rating badge (Never invent ratings; clearly indicate unrated)
        has_valid_rating = movie.vote_average is not None and movie.vote_average > 0.0
        if has_valid_rating:
            rating_text = f"★ {movie.vote_average:.1f}/10"
            rating_fill = (60, 45, 10)
            rating_outline = (200, 160, 20)
            rating_fg = (255, 220, 70)
        else:
            rating_text = "NOT YET RATED"
            rating_fill = (32, 32, 48)
            rating_outline = (60, 60, 85)
            rating_fg = (160, 175, 205)

        rating_w = 170
        rating_x = card_margin_x + pill_w + 16
        self._draw_rounded_rect(
            draw,
            (rating_x, meta_y, rating_x + rating_w, meta_y + pill_h),
            radius=12,
            fill=rating_fill,
            outline=rating_outline,
            width=1,
        )
        draw.text((rating_x + 16, meta_y + 10), rating_text, fill=rating_fg, font=_get_font(20, bold=True))

        # OTT Platform badge (Never present upcoming as currently streaming)
        platform = movie.ott_platform or "Direct Streaming"
        if pin_type == PinType.COMING_SOON:
            plat_text = f"COMING TO {platform.upper()}"
        elif pin_type == PinType.MOVIE_DISCOVERY:
            plat_text = f"ANNOUNCED • {platform.upper()}"
        else:
            plat_text = f"ON {platform.upper()}"

        plat_w = 340
        plat_x = self.width - card_margin_x - plat_w
        self._draw_rounded_rect(
            draw,
            (plat_x, meta_y, plat_x + plat_w, meta_y + pill_h),
            radius=12,
            fill=(10, 50, 90),
            outline=(0, 140, 250),
            width=1,
        )
        draw.text((plat_x + 20, meta_y + 10), plat_text, fill=(100, 210, 255), font=_get_font(20, bold=True))

        # Genres line
        if movie.genres:
            genres_text = " • ".join(movie.genres[:3])
            draw.text((card_margin_x, meta_y + 60), genres_text, fill=(160, 160, 185), font=_get_font(22, bold=False))

        # ── 4. Bottom Footer CTA ─────────────────────────────────────────────
        footer_y = self.height - 130
        self._draw_rounded_rect(
            draw,
            (card_margin_x, footer_y, self.width - card_margin_x, footer_y + 80),
            radius=16,
            fill=(0, 110, 220),
        )
        cta_font = _get_font(28, bold=True)
        draw.text((card_margin_x + 60, footer_y + 24), "Track Streaming Date & Details on otttracker.in →", fill=(255, 255, 255), font=cta_font)

        # ── 5. Save & Dimension Verification ─────────────────────────────────
        assert img.size == (self.width, self.height), f"Invalid dimensions: {img.size}"

        if not filename:
            safe_title = "".join(c for c in movie.title if c.isalnum() or c in ("-", "_")).lower()[:30]
            filename = f"mock_pin_{movie.id}_{safe_title}_{pin_type.value.lower()}.png"

        save_path = self.output_dir / filename
        img.save(save_path, format="PNG", optimize=True)

        logger.info("Generated 1000x1500 mock pin image: %s", save_path)
        return str(save_path), self.width, self.height

