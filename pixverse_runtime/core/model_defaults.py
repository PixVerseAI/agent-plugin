"""Plugin creative defaults, independent of the upstream CLI's own defaults."""

IMAGE_MODEL = "gpt-image-2.6-sunburst"
LEGACY_SUNBURST_MODEL = "gpt-image-2.5-sunburst"
IMAGE_QUALITY = "1440p"
IMAGE_DETAIL = "high"
VIDEO_MODEL = "pixverse-v7"
V7_FLASH = "pixverse-v7-flash"
V7_DRAFT = "pixverse-v7-480draft"
V7_FAMILY = (VIDEO_MODEL, V7_FLASH, V7_DRAFT)
SECONDARY_VIDEO_MODEL = "seedance-2.6"
DEFAULT_VIDEO_MODELS = (VIDEO_MODEL, SECONDARY_VIDEO_MODEL)
VIDEO_QUALITY = "1080p"
FALLBACK_IMAGE_MODEL = "gemini-3.1-flash-lite"
FALLBACK_IMAGE_QUALITY = "1080p"
FALLBACK_VIDEO_MODEL = "v6"
FALLBACK_VIDEO_QUALITY = "540p"
PROMPT_ENHANCE_SKILL = "skills-internal/pixverse-seedance-prompt-enhance/SKILL.md"
PROMPT_SKILLS = {
    **dict.fromkeys(V7_FAMILY, "skills-internal/pixverse-v7-prompting/SKILL.md"),
    "seedance-2.6": PROMPT_ENHANCE_SKILL,
    "seedance-2.6-flash": PROMPT_ENHANCE_SKILL,
}


def fallback_route() -> dict[str, str]:
    return {
        "video_model": FALLBACK_VIDEO_MODEL,
        "video_quality": FALLBACK_VIDEO_QUALITY,
        "image_model": FALLBACK_IMAGE_MODEL,
        "image_quality": FALLBACK_IMAGE_QUALITY,
    }
