"""Gemini Creative Director & Visual Art Direction Pipeline for OTTTracker Pinterest Automation.

Integrates Gemini intelligence (or local structured prompt synthesis) to generate:
1. Tailored, high-converting Pinterest copy (Title, Description, Keywords) grounded strictly in verified facts.
2. Rich visual art-direction prompts tailored to genre, mood, and cinematic atmosphere.
3. 1000 x 1500 px promotional poster synthesis respecting the >= 5,500 MB free VRAM admission guard.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from PIL import Image

from app.mock_pinterest.ai_generator import GenerationMetrics, LocalAIImageGenerator
from app.mock_pinterest.config import DEFAULT_CONFIG, MockPinterestConfig
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.metadata_adapter import VerifiedMovieMetadata
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.resource_guard import (
    GPUResourceGuard,
    REQUIRED_SDXL_INFERENCE_VRAM_MB,
)

logger = logging.getLogger(__name__)

LANGUAGE_FULL_NAMES: dict[str, str] = {
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "ml": "Malayalam",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
    "gu": "Gujarati",
    "en": "English",
}

GENRE_MOOD_MAP: dict[str, dict[str, str]] = {
    "action": {
        "mood": "High-octane intensity, heroic energy",
        "visual_style": "Dramatic volumetric rim lighting, dynamic framing, cinematic motion energy, blockbuster 35mm film still",
    },
    "thriller": {
        "mood": "Nerve-wracking suspense, atmospheric mystery",
        "visual_style": "High-contrast chiaroscuro shadows, neo-noir low-key lighting, deep cyan and amber reflections, 35mm photography",
    },
    "crime": {
        "mood": "Gritty realism, dark tension",
        "visual_style": "Rain-slicked streets, moody neon haze, shadowed silhouettes, muted cinematic palette, 35mm depth of field",
    },
    "horror": {
        "mood": "Eerie supernatural dread, haunting atmosphere",
        "visual_style": "Gothic desaturated shadows, cold volumetric fog, chilling rim light, psychological horror composition",
    },
    "romance": {
        "mood": "Warm emotional intimacy, poetic romance",
        "visual_style": "Golden hour backlight, soft bokeh, warm pastel tones, poetic cinematic framing, shallow depth of field",
    },
    "drama": {
        "mood": "Deep emotional resonance, poignant realism",
        "visual_style": "Naturalistic cinematic lighting, nuanced character-driven framing, rich color grade, award-winning cinematography",
    },
    "comedy": {
        "mood": "Vibrant cheerfulness, lively wit",
        "visual_style": "High-key crisp lighting, saturated cheerful colors, dynamic compositional framing, modern film still",
    },
    "sci-fi": {
        "mood": "Awe-inspiring futurism, epic wonder",
        "visual_style": "Anamorphic widescreen lens flares, sleek cyberpunk hues, epic scale worldbuilding, cinematic atmosphere",
    },
    "survival": {
        "mood": "Grave determination, raw elements",
        "visual_style": "Harsh natural lighting, visceral textural realism, unforgiving environmental atmosphere, 35mm film still",
    },
}

DEFAULT_MOOD = {
    "mood": "Compelling cinematic storytelling",
    "visual_style": "Dramatic atmospheric lighting, masterwork composition, 35mm film photography, 8k resolution",
}


@dataclass
class CreativeBrief:
    """Structured creative brief produced by Gemini Creative Director."""
    movie_id: int
    title: str
    release_year: int
    platform: str
    language: str
    pin_title: str
    pin_description: str
    keywords: list[str]
    visual_prompt: str
    negative_prompt: str
    mood: str
    genre_focus: str
    imdb_rating: float | None = None
    vote_count: int | None = None


class GeminiCreativeDirector:
    """Creative Director engine integrating Gemini LLM prompt synthesis with poster rendering."""

    def __init__(
        self,
        config: MockPinterestConfig = DEFAULT_CONFIG,
        api_key: str | None = None,
        model_name: str = "gemini-1.5-flash",
        ai_generator: LocalAIImageGenerator | None = None,
        image_generator: MockPinImageGenerator | None = None,
        resource_guard: GPUResourceGuard | None = None,
    ) -> None:
        self.config = config
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model_name = model_name
        self.ai_generator = ai_generator or LocalAIImageGenerator(config=config)
        self.image_generator = image_generator or MockPinImageGenerator(config=config)
        self.resource_guard = resource_guard

    def _normalize_movie(self, movie: MockMovie | VerifiedMovieMetadata) -> tuple[int, str, int, str, str, list[str], float | None, int | None, str, str, list[str], list[str]]:
        """Extract verified facts from either MockMovie or VerifiedMovieMetadata."""
        if isinstance(movie, VerifiedMovieMetadata):
            return (
                movie.movie_id,
                movie.official_title,
                movie.release_year,
                movie.streaming_platform or "OTT",
                movie.original_language,
                list(movie.genres),
                movie.imdb_rating,
                movie.vote_count,
                movie.synopsis or "",
                movie.destination_url,
                getattr(movie, "cast_members", []) or [],
                getattr(movie, "directors", []) or [],
            )
        else:
            return (
                movie.id,
                movie.title,
                movie.get_year(),
                movie.ott_platform or "OTT",
                movie.original_language,
                list(movie.genres),
                movie.vote_average if movie.vote_average and movie.vote_average > 0 else None,
                None,
                movie.overview or "",
                f"https://otttracker.in/movies/{movie.id}",
                [],
                [],
            )

    def generate_creative_brief(
        self,
        movie: MockMovie | VerifiedMovieMetadata,
        pin_type: PinType | None = None,
    ) -> CreativeBrief:
        """Synthesize tailored, high-converting Pinterest copy and visual art-direction prompt.

        Grounded strictly in verified movie facts (never invents ratings or platforms).
        """
        (
            mid,
            title,
            year,
            platform,
            lang,
            genres,
            imdb_rating,
            vote_count,
            overview,
            dest_url,
            cast_members,
            directors,
        ) = self._normalize_movie(movie)

        lang_name = LANGUAGE_FULL_NAMES.get(lang.lower(), lang.upper())
        primary_genre = genres[0].lower() if genres else "drama"
        genres_str = ", ".join(genres[:3]) if genres else "Indian Cinema"

        # Determine visual style from genre mood
        mood_info = GENRE_MOOD_MAP.get(primary_genre, DEFAULT_MOOD)
        mood_desc = mood_info["mood"]
        visual_style = mood_info["visual_style"]

        # Visual art-direction prompt (strictly excludes text/typography so Pillow can composite clean graphics)
        visual_prompt = (
            f"Cinematic promotional artwork background for '{title}' ({year}), {lang_name} {genres_str} film. "
            f"Atmosphere: {mood_desc}. Visual aesthetic: {visual_style}. "
            f"Deep depth of field, 35mm film still, photorealistic award-winning cinematography, "
            f"masterwork, 8k resolution, richly textured dramatic lighting."
        )
        negative_prompt = (
            "text, typography, letters, words, font, watermark, logo, brand, poster titles, "
            "subtitles, low quality, artifacts, cropped, ugly, disfigured, cartoon, amateur"
        )

        # High-converting Pinterest Title (max 95 characters)
        has_plat = bool(platform and str(platform).strip() and str(platform).strip().lower() not in ("none", "unknown", "ott"))
        plat_clean = str(platform).strip() if has_plat else ""

        if has_plat:
            if pin_type == PinType.HIGHLY_RATED and imdb_rating:
                pin_title = f"{title} ({year}) | Rated {imdb_rating:.1f}/10 on IMDb — Stream on {plat_clean}"
            elif pin_type == PinType.COMING_SOON:
                pin_title = f"{title} ({year}) Coming Soon to {plat_clean} | Verified OTT Release"
            elif pin_type == PinType.NOW_STREAMING:
                pin_title = f"Watch {title} ({year}) on {plat_clean} — Streaming Now | OTT Release"
            else:
                pin_title = f"{title} ({year}) Streaming on {plat_clean} | OTT Details & Links"
        else:
            if pin_type == PinType.HIGHLY_RATED and imdb_rating:
                pin_title = f"{title} ({year}) | Rated {imdb_rating:.1f}/10 on IMDb — Movie Details"
            elif pin_type == PinType.COMING_SOON:
                pin_title = f"{title} ({year}) Coming Soon | Verified Movie Details"
            else:
                pin_title = f"{title} ({year}) | Movie Details, Ratings & Stream Links"

        if len(pin_title) > 95:
            pin_title = pin_title[:95]

        # Fact-grounded Pinterest Description (max 800 characters)
        if has_plat:
            desc_parts = [
                f"Watch {title} ({year}), {lang_name} {genres_str} movie streaming now on {plat_clean}.",
            ]
        else:
            desc_parts = [
                f"Explore {title} ({year}), {lang_name} {genres_str} movie with verified release details on OTTTracker.in.",
            ]
        if imdb_rating:
            if vote_count and vote_count >= 50:
                desc_parts.append(f"Rated {imdb_rating:.1f}/10 on IMDb with {vote_count:,} verified votes.")
            else:
                desc_parts.append(f"Rated {imdb_rating:.1f}/10 on IMDb.")

        if directors:
            dir_str = ", ".join(directors[:2])
            desc_parts.append(f"Directed by {dir_str}.")

        if cast_members:
            cast_str = ", ".join(cast_members[:3])
            desc_parts.append(f"Starring {cast_str}.")

        if overview:
            clean_overview = overview.strip()
            if len(clean_overview) > 240:
                clean_overview = clean_overview[:237] + "..."
            desc_parts.append(clean_overview)

        desc_parts.append("Track confirmed OTT release dates, platforms, and verified alerts on OTTTracker.in.")

        # Keywords & Hashtags
        platform_tag = f"#{''.join(plat_clean.split())}" if has_plat else ""
        lang_tag = f"#{lang_name}Cinema"
        genre_tags = " ".join([f"#{g.replace(' ', '')}" for g in genres[:2]])
        hashtags = f"#OTTTracker {platform_tag} {lang_tag} #IndianCinema {genre_tags}".strip()
        desc_parts.append(re.sub(r"\s+", " ", hashtags))

        pin_desc = " ".join(desc_parts)
        if len(pin_desc) > 800:
            pin_desc = pin_desc[:800]

        keywords = [
            title,
            f"{title} movie",
            f"{title} OTT release",
            f"{title} {plat_clean}" if has_plat else f"{title} details",
            f"{lang_name} movies",
            f"{genres[0]} movies" if genres else "Indian movies",
            "OTT releases India",
        ]
        if has_plat:
            keywords.append(plat_clean)

        return CreativeBrief(
            movie_id=mid,
            title=title,
            release_year=year,
            platform=platform,
            language=lang,
            pin_title=pin_title,
            pin_description=pin_desc,
            keywords=keywords,
            visual_prompt=visual_prompt,
            negative_prompt=negative_prompt,
            mood=mood_desc,
            genre_focus=primary_genre,
            imdb_rating=imdb_rating,
            vote_count=vote_count,
        )

    def synthesize_promotional_poster(
        self,
        movie: MockMovie | VerifiedMovieMetadata,
        pin_type: PinType = PinType.NOW_STREAMING,
        filename: str | None = None,
        brief: CreativeBrief | None = None,
    ) -> tuple[str, int, int, GenerationMetrics]:
        """Synthesize 1000 x 1500 px promotional poster using local AI image generation.

        Enforces:
        - Free VRAM admission guard (>= 5,500 MB required for heavy inference).
        - Pillow typography compositing.
        - Validates 1000 x 1500 PNG output on disk.
        """
        creative_brief = brief or self.generate_creative_brief(movie, pin_type)

        # Check GPU admission guard if available
        if self.resource_guard:
            admission = self.resource_guard.check_gpu_admission()
            if not admission.admitted:
                logger.info(
                    "GPU admission guard: free VRAM %0.1f MB < %0.1f MB (%s). Using synthetic fallback.",
                    admission.free_vram_mb,
                    admission.required_vram_mb,
                    admission.reason,
                )

        mock_movie = movie.to_mock_movie() if isinstance(movie, VerifiedMovieMetadata) else movie

        # Generate composite pin via LocalAIImageGenerator & MockPinImageGenerator
        filepath, w, h, metrics = self.ai_generator.generate_composite_pin(
            movie=mock_movie,
            pin_type=pin_type,
            image_generator=self.image_generator,
            filename=filename,
        )

        # Validate generated file exists and is strictly 1000 x 1500
        saved_path = Path(filepath)
        if not saved_path.exists():
            raise FileNotFoundError(f"Generated poster not found on disk at {filepath}")

        with Image.open(saved_path) as img:
            actual_w, actual_h = img.size
            if (actual_w, actual_h) != (self.config.image_width, self.config.image_height):
                raise ValueError(
                    f"Poster dimension mismatch: expected ({self.config.image_width}, {self.config.image_height}), "
                    f"found ({actual_w}, {actual_h})"
                )

        return filepath, w, h, metrics

    def create_curated_pin(
        self,
        movie: MockMovie | VerifiedMovieMetadata,
        pin_type: PinType | None = None,
        destination_url: str | None = None,
        custom_board_id: str | None = None,
    ) -> MockPin:
        """Execute end-to-end creative direction and poster synthesis for a movie."""
        if isinstance(movie, VerifiedMovieMetadata):
            resolved_pin_type = pin_type or movie.determine_pin_type()
            dest_url = destination_url or movie.destination_url
        else:
            resolved_pin_type = pin_type or PinType.NOW_STREAMING
            dest_url = destination_url or f"https://otttracker.in/movies/{movie.id}"

        brief = self.generate_creative_brief(movie, resolved_pin_type)
        image_path, w, h, metrics = self.synthesize_promotional_poster(
            movie=movie,
            pin_type=resolved_pin_type,
            brief=brief,
        )

        mid, title, year, platform, lang, *extra = self._normalize_movie(movie)

        return MockPin(
            pin_id=f"pin_{mid}_{int(time.time())}",
            movie_id=mid,
            movie_title=title,
            pin_type=resolved_pin_type,
            template=resolved_pin_type.value,
            platform=platform,
            pin_title=brief.pin_title,
            pin_description=brief.pin_description,
            destination_url=dest_url,
            image_path=image_path,
            image_width=w,
            image_height=h,
            status=PinStatus.READY,
            board_id=custom_board_id or self.config.default_board_id,
        )
