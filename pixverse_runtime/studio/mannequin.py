"""Local performance plate preparation and comparison. Only queue run can spend."""

from __future__ import annotations

import json
import math
import re
import shlex
import subprocess
from fractions import Fraction
from pathlib import Path

from . import media
from .pixverse import validate_create_argv
from .state import plugin_root

MODELS = ("pixverse-v7", "seedance-2.6", "seedance-2.6-flash")
ENCODE = ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def _ff(*args):
    media._run([media._require("ffmpeg"), "-nostdin", "-v", "error", "-n", *map(str, args)])


def _resources():
    root = plugin_root()
    base = root / "skills"
    if (root / "packages/skills/catalog.json").is_file():
        base = root / "packages/skills/codex"
    return base / "pixverse-video-restyle"


def _segments(start, end, cuts, minimum):
    """Prefer shot boundaries. Leave a frame margin below the 30 s input limit."""
    while True:
        stop = next(
            (x for x in cuts if start + minimum <= x <= min(start + 29.8, end - minimum)), None
        )
        if stop is None:
            if end - start <= 29.8:
                yield start, end
                return
            stop = start + (end - start) / math.ceil((end - start) / 29.8)
        yield start, stop
        start = stop


def _cast(templates, plan, shot, folder):
    scenes = plan.get("scenes", {})
    footage = plan.get("base", "mannequin") == "footage"
    if plan.get("base", "mannequin") not in ("mannequin", "footage") or (footage and not scenes):
        raise ValueError("Use base mannequin or footage. Footage needs scenes.")
    text = shot["cast"]
    keys = list(dict.fromkeys(re.findall(r"\{([^{}]+)\}", text)))
    if not keys or re.search(r"@image\d", text):
        raise ValueError("Use {character} keys for each cast member.")
    images = []
    for key in keys:
        character = plan["characters"][key]
        images.append((folder / character["image"]).resolve())
        text = text.replace("{" + key + "}", f"@image{len(images)} ({character['look']})")
    if "{" in text or "}" in text:
        raise ValueError("Unresolved cast placeholder.")
    prompt = templates["cast-prompt"]
    if scenes or "scene" in shot:
        images.append((folder / scenes[shot["scene"]]).resolve())
        prompt = templates["cast-footage-prompt" if footage else "cast-scene-prompt"]
    return prompt.format(
        CAST=text, SCENE=f"@image{len(images)}", SETTING=shot.get("setting", "")
    ), images


def _plate(templates, root, lead, keep, note):
    rule = (
        "LEAD: No lead is present. Use only WHITE mannequins from @image2. No red mannequin."
        if lead.lower() == "nobody"
        else f"LEAD: {lead} becomes the solid RED mannequin from @image1. Exactly one red mannequin, the same person wherever visible."
    )
    prompt = templates["prompt"].format(LEAD_RULE=rule, KEEP=keep)
    if note:
        prompt += "\n\nNOTE: " + note
    return prompt, [root / "assets" / f"mannequin-{color}.png" for color in ("red", "white")]


def prepare(args):
    source = Path(args.file).expanduser().resolve()
    info = media.probe(source)
    if not info.has_video or not info.fps:
        raise ValueError("Expected video with a known frame rate.")
    duration = float(info.video_duration or info.duration)
    root = _resources()
    templates = json.loads((root / "references/mannequin-prompts.json").read_text(encoding="utf-8"))
    minimum = 3 if args.model == "pixverse-v7" else 4
    out = Path(args.out).resolve()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project):
        raise ValueError("Use a project slug with letters, digits, underscores and hyphens.")
    if args.plan:
        if args.lead or args.keep or args.note:
            raise ValueError("Use cast and setting inside the casting plan.")
        plan_path = Path(args.plan).resolve()
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        shots = plan["shots"]
    elif args.shots:
        shots = [
            {"start": a, "end": b} for a, b in (pair.split("-") for pair in args.shots.split(","))
        ]
    else:
        cuts = [row["time"] for row in media.boundaries(source, threshold=0.2)]
        shots = [{"start": a, "end": b} for a, b in _segments(0, duration, cuts, minimum)]
    if not isinstance(shots, list) or not shots:
        raise ValueError("At least one shot is required.")
    name = "cast" if args.plan else "mannequin"
    tasks = []
    parts = []
    for i, shot in enumerate(shots, 1):
        a, b = float(shot["start"]), float(shot["end"])
        if not (
            0 <= a < b <= duration + 0.001 and 1 / info.fps - 1e-6 <= min(duration, b) - a <= 30
        ):
            raise ValueError(f"Shot {i} must be within the video and last one frame to 30 seconds.")
        if args.plan:
            prompt, images = _cast(templates, plan, shot, plan_path.parent)
        else:
            prompt, images = _plate(
                templates,
                root,
                args.lead or "the most prominent person in @video1",
                args.keep or "stairs, railings, escalators, seats, tables",
                args.note,
            )
        for image in images:
            if not image.is_file() or image.suffix.lower() not in {
                ".png",
                ".jpg",
                ".jpeg",
                ".webp",
            }:
                raise ValueError(f"Expected a local reference image: {image}")
        key = f"{name}-{i:03d}"
        clip = out / f"{key}.mp4"
        argv = [
            "pixverse",
            "create",
            "reference",
            "--model",
            args.model,
            "--quality",
            args.quality,
            "--duration",
            "auto",
            "--aspect-ratio",
            "auto",
            "--videos",
            str(clip),
            "--images",
            *map(str, images),
            "--prompt",
            prompt,
        ]
        validate_create_argv(argv)
        tasks.append({"id": key, "cmd": shlex.join(argv)})
        parts.append({"id": key, "start": a, "end": min(b, duration)})
    meta = {
        "source": str(source),
        "name": name,
        "parts": parts,
        "green": not args.plan or not plan.get("scenes"),
    }
    queue = {"project": args.project, "tasks": tasks}
    if args.dry_run:
        return {**meta, **queue}
    out.mkdir(parents=True, exist_ok=False)
    for part in parts:
        length = part["end"] - part["start"]
        vf = (
            "scale=720:720:force_original_aspect_ratio=increase:force_divisible_by=2,setsar=1"
            if min(info.width, info.height) < 720
            else "scale=ceil(iw/2)*2:ceil(ih/2)*2,setsar=1"
        )
        if length < minimum:
            vf += f",tpad=stop_mode=clone:stop_duration={minimum + 0.1 - length}"
        _ff(
            "-ss",
            part["start"],
            "-t",
            length,
            "-i",
            source,
            "-an",
            "-vf",
            vf,
            *ENCODE,
            out / (part["id"] + ".mp4"),
        )
        prepared = media.probe(out / (part["id"] + ".mp4"))
        part["input_duration"] = float(prepared.video_duration or prepared.duration)
        if not minimum <= part["input_duration"] <= 30:
            raise ValueError(f"Check padded reference duration for {part['id']}.")
    for filename, data in (("assembly.json", meta), ("queue.json", queue)):
        (out / filename).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return {**meta, "queue": str(out / "queue.json")}


def _low_green(path: Path, duration: float) -> bool:
    """Flag possible missing backdrops. Tight crops can legitimately have little green."""
    try:
        pixels = subprocess.run(
            [
                media._require("ffmpeg"),
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(path),
                "-t",
                str(duration),
                "-an",
                "-vf",
                "fps=2,scale=64:64",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            capture_output=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired as exc:
        raise media.MediaToolError(
            f"Background sampling timed out for {path}. "
            "Retry mannequin-finish with the downloaded files without regenerating."
        ) from exc
    if pixels.returncode:
        raise media.MediaToolError(f"Cannot sample the background in {path}")
    size = 64 * 64 * 3
    for offset in range(0, len(pixels.stdout) - size + 1, size):
        frame = pixels.stdout[offset : offset + size]
        hits = sum(
            g > 80 and g > 1.6 * max(r, b) for r, g, b in zip(frame[::3], frame[1::3], frame[2::3])
        )
        if hits < 0.08 * 64 * 64:
            return True
    return False


def finish(args):
    folder = Path(args.folder).resolve()
    meta = json.loads((folder / "assembly.json").read_text(encoding="utf-8"))
    source = Path(meta["source"]).resolve()
    info = media.probe(source)
    parts = meta["parts"]
    name = meta["name"]
    if name not in ("cast", "mannequin") or not parts or len(parts) != len(args.results):
        raise ValueError("Provide one generated file per shot in queue order.")
    rate = Fraction(info.fps).limit_denominator(100000)
    width, height = info.display_size
    w, h = width + width % 2, height + height % 2
    fit = f"fps={rate},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p"
    audio = info.has_audio and not args.no_audio
    inputs = ["-i", source]
    chains = []
    if audio:
        # Fill the timeline before trimming so even a wholly silent selection has samples.
        labels = "".join(f"[source_audio{i}]" for i in range(len(parts)))
        chains.append(f"[0:a]aresample=first_pts=0,apad,asplit={len(parts)}{labels}")
    warnings = []
    duration = 0
    for i, (part, result) in enumerate(zip(parts, args.results)):
        a, b = float(part["start"]), float(part["end"])
        if not 0 <= a < b <= float(info.video_duration or info.duration) + 0.001:
            raise ValueError("Invalid assembly interval.")
        length = b - a
        frame_start = round(duration * info.fps)
        duration += length
        frames = max(1, round(duration * info.fps) - frame_start)
        path = Path(result).resolve()
        rendered = media.probe(path)
        if not rendered.has_video:
            raise ValueError(f"No video in {path}")
        if (
            abs(float(rendered.video_duration or rendered.duration) - float(part["input_duration"]))
            > 0.3
        ):
            warnings.append(f"Shot {i + 1}: check retiming against the prepared input.")
        if meta.get("green") and _low_green(path, length):
            warnings.append(
                f"Shot {i + 1}: little green in a sample. Check the crop and background."
            )
        inputs.extend(["-i", path])
        align = (
            f"setpts=PTS-STARTPTS,{fit},tpad=stop_mode=clone:stop={frames},trim=end_frame={frames}"
        )
        chains.append(f"[0:v]trim=start={a}:end={b},{align}[s{i}]")
        chains.append(f"[{i + 1}:v]{align}[v{i}]")
        if audio:
            chains.append(f"[source_audio{i}]atrim=start={a}:end={b},asetpts=PTS-STARTPTS[a{i}]")
    for stream in ("s", "v", "a") if audio else ("s", "v"):
        tags = "".join(f"[{stream}{i}]" for i in range(len(parts)))
        chains.append(
            tags + f"concat=n={len(parts)}:v={int(stream != 'a')}:a={int(stream == 'a')}[{stream}]"
        )
    chains.append("[v]split=2[final][copy]")
    chains.append("[s][copy]" + ("hstack" if h > w else "vstack") + "=shortest=1[compare]")
    dest = Path(args.out).resolve()
    dest.mkdir(parents=True, exist_ok=False)
    final = dest / f"{name}.mp4"
    compare = dest / "compare.mp4"
    sheet = dest / "compare.png"
    if audio:
        chains.append("[a]asplit=2[sound][compare_sound]")

    def output(tag, path, sound):
        return ["-map", tag, *(["-map", sound, "-c:a", "aac"] if audio else []), *ENCODE, path]

    _ff(
        *inputs,
        "-filter_complex",
        ";".join(chains),
        *output("[final]", final, "[sound]"),
        *output("[compare]", compare, "[compare_sound]"),
    )
    n = min(48, max(1, math.ceil(duration * 2)))
    _ff(
        "-i",
        compare,
        "-vf",
        f"fps={n / duration},scale=320:-2,tile={min(6, n)}x{math.ceil(n / 6)}",
        "-frames:v",
        "1",
        sheet,
    )
    return {"video": str(final), "compare": str(compare), "sheet": str(sheet), "warnings": warnings}
