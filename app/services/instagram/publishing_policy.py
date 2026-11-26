"""Instagram publishing authorization policy.

Enforces a fail-closed global publishing lock by default, with strict single-post
approval authorization for manual administrator-approved publications.
"""

from typing import Optional


class InstagramPublishingDisabled(RuntimeError):
    """Raised when publishing is attempted while locked or unauthorized."""
    pass


# Global publishing lock remains active.
# To authorize publication of exactly ONE approved post, this variable must be
# explicitly set to that specific post's integer ID.
# When None, all publishing (automatic and manual) fails closed.
APPROVED_SINGLE_POST_ID: Optional[int] = None


def require_publishing_authorization(post_id: Optional[int] = None) -> None:
    """Enforce fail-closed single-post publishing authorization.

    Args:
        post_id: The ID of the post attempting publication.

    Raises:
        InstagramPublishingDisabled: If global lock is active or post_id is not
            the authorized single post.
    """
    if APPROVED_SINGLE_POST_ID is None:
        raise InstagramPublishingDisabled(
            "Instagram publishing is globally locked. No single-post publication is authorized."
        )

    if post_id is None or post_id != APPROVED_SINGLE_POST_ID:
        raise InstagramPublishingDisabled(
            f"Instagram publishing is locked. Post ID {post_id} is not authorized (authorized: {APPROVED_SINGLE_POST_ID})."
        )

