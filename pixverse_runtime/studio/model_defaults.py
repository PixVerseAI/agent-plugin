"""Plugin creative defaults, independent of the upstream CLI's own defaults."""

from ..core.model_defaults import (
    DEFAULT_VIDEO_MODELS as DEFAULT_VIDEO_MODELS,
)
from ..core.model_defaults import (
    PROMPT_ENHANCE_SKILL as PROMPT_ENHANCE_SKILL,
)
from ..core.model_defaults import (
    SECONDARY_VIDEO_MODEL as SECONDARY_VIDEO_MODEL,
)
from ..core.model_defaults import (
    VIDEO_MODEL as VIDEO_MODEL,
)
from ..core.model_defaults import (
    VIDEO_QUALITY as VIDEO_QUALITY,
)

IMAGE_MODEL = "gpt-image-2.6-sunburst"
IMAGE_QUALITY = "1440p"  # PixVerse's 2K image tier.
IMAGE_DETAIL = "high"
FALLBACK_IMAGE_MODEL = "gemini-3.1-flash-lite"
FALLBACK_IMAGE_QUALITY = "1080p"
FALLBACK_VIDEO_MODEL = "v6"
FALLBACK_VIDEO_QUALITY = "540p"


def fallback_route() -> dict[str, str]:
    return {
        "video_model": FALLBACK_VIDEO_MODEL,
        "video_quality": FALLBACK_VIDEO_QUALITY,
        "image_model": FALLBACK_IMAGE_MODEL,
        "image_quality": FALLBACK_IMAGE_QUALITY,
    }
