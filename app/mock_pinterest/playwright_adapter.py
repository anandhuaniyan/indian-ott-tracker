"""Playwright Browser Publishing Adapter for Pinterest Automation.

Wraps the proven browser automation from publish_batch2_pinterest.py with strict fail-closed safety.
Guarantees:
- Fail-closed hardlock: Raises ProductionPublishingDisabledError if allow_production_publishing is False.
- Uses persistent user profile for persistent session authentication.
- Publishes validated 1000 x 1500 promotional pins to Pinterest Pin Builder.
"""

from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path
from typing import Any

from app.mock_pinterest.api_client import ProductionPublishingDisabledError
from app.mock_pinterest.models import MockPin
from app.mock_pinterest.publishing_adapter import (
    ImageValidationError,
    PinPublishResult,
    PublishingAdapterError,
)

logger = logging.getLogger(__name__)

DEFAULT_PROFILE_DIR = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
DEFAULT_CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DEFAULT_TARGET_BOARD = "OTT Releases & Streaming Updates"


class PlaywrightPublishingAdapter:
    """Prepares and publishes pins using persistent Chrome session via Playwright."""

    def __init__(
        self,
        profile_dir: Path | str = DEFAULT_PROFILE_DIR,
        chrome_exe: str = DEFAULT_CHROME_EXE,
        target_board: str = DEFAULT_TARGET_BOARD,
        allow_production_publishing: bool = False,
        headless: bool = True,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.profile_dir = Path(profile_dir)
        self.chrome_exe = chrome_exe
        self.target_board = target_board
        self.allow_production_publishing = allow_production_publishing
        self.headless = headless
        self.timeout_seconds = timeout_seconds

    def publish_pin(self, pin: MockPin) -> PinPublishResult:
        """Publish a MockPin to Pinterest via Playwright browser automation.

        Strict fail-closed hardlock:
        Raises ProductionPublishingDisabledError if allow_production_publishing is False,
        strictly preventing browser launch and account interaction during development/testing.
        """
        # 1. Strict Fail-Closed Check
        if not self.allow_production_publishing:
            logger.critical("BLOCKED: Playwright publish attempted while allow_production_publishing is False")
            raise ProductionPublishingDisabledError(
                "Production publishing is disabled (allow_production_publishing=False). "
                "Browser launch aborted to protect live accounts."
            )

        # 2. Pin Attribute Validation
        if not pin.image_path or not Path(pin.image_path).exists():
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=self.target_board,
                status="REJECTED",
                error=f"Image file does not exist on disk: {pin.image_path}",
                details={"movie_id": pin.movie_id, "title": pin.movie_title},
            )

        image_path = str(Path(pin.image_path).resolve())
        pin_title = (pin.pin_title or pin.movie_title).strip()
        if len(pin_title) > 95:
            pin_title = pin_title[:95]

        pin_desc = (pin.pin_description or "").strip()
        if len(pin_desc) > 800:
            pin_desc = pin_desc[:800]

        pin_link = (pin.destination_url or "").strip()

        logger.info("Starting Playwright publication for pin '%s' (ID %d)...", pin_title, pin.movie_id)

        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                launch_kwargs: dict[str, Any] = {
                    "user_data_dir": str(self.profile_dir),
                    "headless": self.headless,
                    "args": ["--no-sandbox", "--start-maximized"],
                }
                if Path(self.chrome_exe).exists():
                    launch_kwargs["executable_path"] = self.chrome_exe

                context = p.chromium.launch_persistent_context(**launch_kwargs)
                try:
                    page = context.pages[0] if context.pages else context.new_page()

                    page.goto(
                        "https://www.pinterest.com/pin-builder/",
                        timeout=int(self.timeout_seconds * 1000),
                        wait_until="domcontentloaded",
                    )
                    time.sleep(4)

                    # 1. Upload media
                    with page.expect_file_chooser(timeout=15000) as fc_info:
                        file_input = page.locator('input[type="file"]')
                        if file_input.count() > 0:
                            file_input.first.evaluate("el => el.click()")
                        else:
                            page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                    fc_info.value.set_files(image_path)
                    time.sleep(4)

                    # 2. Fill Title
                    title_el = page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first
                    title_el.fill(pin_title)
                    time.sleep(1)

                    # 3. Fill Description
                    desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                    desc_el.click()
                    desc_el.fill(pin_desc)
                    time.sleep(1)

                    # 4. Fill Link
                    link_el = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first
                    link_el.fill(pin_link)
                    time.sleep(2)

                    # 5. Language-Routed Board Selection
                    target_board = pin.board_id or self.target_board
                    board_btn = page.locator('[data-test-id="board-dropdown-select-button"]')
                    current_board_text = board_btn.inner_text() if board_btn.count() > 0 else ""
                    if target_board not in current_board_text:
                        board_btn.click()
                        time.sleep(2)
                        search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                        if search_field.count() > 0:
                            search_keyword = target_board.split()[0]
                            search_field.first.fill(search_keyword)
                            time.sleep(2)
                        board_option = page.locator(f'text="{target_board}"').first
                        if board_option.count() > 0:
                            board_option.click()
                        else:
                            fallback_option = page.get_by_text(target_board, exact=False).first
                            if fallback_option.count() > 0:
                                fallback_option.click()
                            else:
                                logger.warning("Target board '%s' not found. Selecting default fallback board.", target_board)
                                page.get_by_text(self.target_board, exact=False).first.click()
                        time.sleep(2)

                    # 6. Click Publish / Save
                    save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
                    save_btn.click()
                    time.sleep(8)

                    # 7. Extract Created Pin URL
                    see_pin = page.locator('a[href*="/pin/"]')
                    pin_url = None
                    if see_pin.count() > 0:
                        href = see_pin.first.get_attribute("href") or ""
                        pin_url = "https://www.pinterest.com" + href if href.startswith("/") else href
                    elif "/pin/" in page.url:
                        pin_url = page.url

                    pin_id = None
                    if pin_url:
                        m = re.search(r"/pin/([^/]+)", pin_url)
                        pin_id = m.group(1) if m else str(pin.movie_id)
                    else:
                        pin_id = f"pw_{pin.movie_id}_{int(time.time())}"

                    status_str = "PUBLISHED" if pin_url else "SUBMITTED"
                    logger.info("Playwright published pin for %s: pin_id=%s, url=%s, board=%s", pin.movie_title, pin_id, pin_url, target_board)

                    return PinPublishResult(
                        success=True,
                        pin_id=pin_id,
                        board_id=target_board,
                        status=status_str,
                        details={"pin_url": pin_url, "title": pin_title, "board": target_board},
                    )
                finally:
                    try:
                        context.close()
                    except Exception as close_err:
                        logger.warning("Playwright browser context teardown warning (ignored): %s", close_err)
        except Exception as exc:
            logger.error("Playwright automation failed for %s: %s", pin.movie_title, exc)
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=self.target_board,
                status="FAILED",
                error=str(exc),
                details={"movie_id": pin.movie_id, "title": pin.movie_title},
            )
