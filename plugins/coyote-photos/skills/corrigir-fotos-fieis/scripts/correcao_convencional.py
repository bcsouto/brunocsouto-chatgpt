"""Coyote Photos: automatic tonal correction, manual controls and exact region protection."""
import argparse
from arquivos import regular, check_path, MIB, FORMATS
from contextlib import ExitStack
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageCms, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from diagnostico import analyze, low_light, smoothstep, neutral_balance
from protecao import protected_boxes, restore_regions, check_coverage
from detalhes import detail_tile, refine_detail, deblock, detail_estimate
from contraste_local import local_contrast, shoulder
from validacao import channel_clip, difference_stats, quality_report
from comparacao import make_comparison
from ampliacao import enlarge

from diagnostico_regional import diagnose
from planejamento import execution
from textura import regional_texture
from iluminacao import balance_subjects
from avaliacao_regional import evaluate
from auditoria_processamento import audit
VERSION = "0.8.2"
LIMITS = {
    "conservador": {"exposure": (-1, 1), "contrast": (.9, 1.15),
        "saturation": (.9, 1.1), "gain": (.9, 1.1), "curve": (-.15, .15),
        "gamma": (.9, 1.1), "denoise": (0, .15), "sharpen": (0, .5),
        "shadows": (0, .35), "highlights": (0, .35)},
    "intenso": {"exposure": (-2, 2), "contrast": (.65, 1.8),
        "saturation": (0, 1.7), "gain": (.7, 1.4), "curve": (-.5, .5),
        "gamma": (.65, 1.5), "denoise": (0, .4), "sharpen": (0, 1.5),
        "shadows": (0, .75), "highlights": (0, .75)},
}
LIMITS["equilibrado"] = dict(LIMITS["conservador"], shadows=(0,.55), highlights=(0,.55),
                            contrast=(.82,1.35), saturation=(.8,1.25), sharpen=(0,.8))
DEFAULT_NOTE = "Detalhes ausentes na origem não são reconstruídos."


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bounded(low, high):
    def parse(value):
        try:
            number = float(value)
        except ValueError as exc:
            raise argparse.ArgumentTypeError("Expected a finite number") from exc
        if not math.isfinite(number) or not low <= number <= high:
            raise argparse.ArgumentTypeError(f"Expected finite number in [{low}, {high}]")
        return number
    return parse


def clipping(im):
    hist = im.convert("RGB").histogram()
    n = im.width * im.height * 3
    return {
        "black": sum(hist[c * 256] for c in range(3)) / n,
        "white": sum(hist[c * 256 + 255] for c in range(3)) / n,
    }


def validate_srgb(icc, mode):
    """Validate with LittleCMS and a sampled transform, not the profile name alone."""
    if not icc:
        return {"status": "untagged", "description": None,
                "note": "No ICC supplied; no color-space conversion or profile assignment."}
    if mode != "RGB":
        raise ValueError("Tagged grayscale requires a color-managed editor; RGB sRGB only")
    if len(icc) > 4 * 1024 * 1024:
        raise ValueError("ICC exceeds 4 MiB")
    try:
        profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        description = ImageCms.getProfileDescription(profile).strip()
        if profile.profile.xcolor_space.strip() != "RGB":
            raise ValueError("ICC is not an RGB profile")
        if not re.search(r"\bsrgb\b|iec\s*61966", description, re.IGNORECASE):
            raise ValueError("ICC is not recognized as sRGB")
        target = ImageCms.createProfile("sRGB")
        transform = ImageCms.buildTransformFromOpenProfiles(
            profile, target, "RGB", "RGB",
            renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
        levels = [round(i * 255 / 8) for i in range(9)]
        samples = [(r, g, b) for r in levels for g in levels for b in levels]
        samples += [(v, v, v) for v in range(256)]
        grid = Image.new("RGB", (len(samples), 1))
        grid.putdata(samples)
        converted = ImageCms.applyTransform(grid, transform)
        diffs = [abs(a-b) for a, b in zip(grid.tobytes(), converted.tobytes())]
        maximum, mean = max(diffs), sum(diffs) / len(diffs)
        if maximum > 3 or mean > .5:
            raise ValueError("ICC name resembles sRGB but color behavior differs")
    except Exception as exc:
        raise ValueError(f"Unsupported/invalid ICC: {exc}. Use a color-managed editor "
                         "or an explicitly converted sRGB copy; do not strip the profile.") from exc
    return {"status": "recognized_srgb", "description": description,
            "sha256": hashlib.sha256(icc).hexdigest(),
            "sample_max_error": maximum, "sample_mean_error": mean,
            "preserved_byte_for_byte": True, "conversion": False}


def region_mask(size, regions, feather):
    if not regions:
        return Image.new("L", size, 255)
    combined = Image.new("L", size, 0)
    width, height = size
    for left, top, right, bottom in regions:
        box = (math.floor(left * width), math.floor(top * height),
               math.ceil(right * width), math.ceil(bottom * height))
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).rectangle(
            (box[0], box[1], box[2]-1, box[3]-1), fill=255)
        radius = feather * min(box[2]-box[0], box[3]-box[1])
        if radius:
            mask = mask.filter(ImageFilter.GaussianBlur(radius))
        combined = ImageChops.lighter(combined, mask)
    return combined


def lift_shadows(image, amount, regions=(), feather=.15):
    """Pointwise tonal mask times optional feathered regions; no inferred detail."""
    luminance = image.convert("L")
    weights = []
    for v in range(256):
        x = v / 255
        # Keep absolute black unchanged; fade the lift through midtones.
        weights.append(round(255 * smoothstep(x / .10)
                             * (1 - smoothstep((x - .22) / .48))))
    mask = luminance.point(weights)
    if image.mode == "RGB":
        r, g, b = image.split()
        peak = ImageChops.lighter(ImageChops.lighter(r, g), b)
    else:
        peak = image
    protection = peak.point([
        round(255 * (1 - smoothstep((v - 224) / 20))) for v in range(256)])
    mask = ImageChops.multiply(mask, protection)
    mask = ImageChops.multiply(mask, region_mask(image.size, regions, feather))
    mask = mask.point([round(v * amount) for v in range(256)])
    target_table = [round(255 * (v / 255) ** .6) for v in range(256)]
    target = image.point(target_table * (3 if image.mode == "RGB" else 1))
    return Image.composite(target, image, mask), mask


def soften_highlights(image, amount, regions=(), feather=.15):
    """Reduce bright tones with a continuous mask; clipped detail is not recovered."""
    mask = image.convert("L").point([
        round(255 * smoothstep((v / 255 - .45) / .40) * amount)
        for v in range(256)])
    mask = ImageChops.multiply(mask, region_mask(image.size, regions, feather))
    table = [round(255 * (v / 255) ** 1.5) for v in range(256)]
    target = image.point(table * (3 if image.mode == "RGB" else 1))
    return Image.composite(target, image, mask), mask


def adaptive(image, stats, mode):
    """Monotone point curves. No denoising, retouch or spatial inference."""
    strength = {"conservador": .64, "equilibrado": 1., "intenso": 1.42}[mode]
    low, mid, high = stats["p2"], stats["p50"], stats["p98"]
    span = high-low
    # Do not stretch blank, nearly constant, or strictly two-tone images.
    if (span < 9 and abs(mid-127) < 36) or sum(v > 0 for v in image.convert("L").histogram()) <= 2:
        return image, {"reason": "insufficient_tonal_range"}
    dark = smoothstep((129-mid)/94)
    bright = smoothstep((mid-127)/88)
    flat = smoothstep((215-span)/133)
    # Smooth, bounded exposure lift or compression plus independent shadow relief.
    bias = (37*dark-34*bright) * (1-.10*flat)
    shadow = (2+23*smoothstep(stats["shadow_share"]/.57))*(1-bright)
    shoulder = (2+17*smoothstep(stats["bright_share"]/.46))*(1-dark*.6)
    # A night portrait can contain both deep shadows and near-white lamps.
    glare = smoothstep((high-192)/46)*smoothstep(stats["bright_share"]/.055)
    contrast = (7+19*flat) * (1-max(bright,dark))**2
    # Movement is capped in both tails. Keep strictly black/white endpoints.
    table = [0]
    for v in range(1, 255):
        x = v/255
        k = 4*x*(1-x)
        delta = (bias*k**.85*(1-glare*smoothstep((x-.52)/.30) if bias>0 else 1)
                 + shadow*(1-x)**3*smoothstep(x/.24)
                 - (shoulder+glare*11)*x**3*smoothstep((1-x)/.24)
                 + contrast*math.sin(2*math.pi*(x-.5)))
        y = round(v+strength*delta)
        table.append(max(table[-1], min(254, max(1, y))))
    table.append(255)
    # Keep a positive slope to avoid long runs of a single tone.
    for i in range(1,256):
        table[i] = round(.28*i + .72*table[i])
    adjusted = image.point(table * len(image.getbands()))
    return adjusted, {"strength":strength, "curve_samples":{str(i):table[i] for i in
                        (0,16,32,64,96,128,160,192,224,240,255)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=LIMITS, default="equilibrado",
                        help="Adaptive unless manual adjustments are specified")
    parser.add_argument("--workflow",choices=("documental","natural","avancada","hibrida","reconstrutiva"),default="avancada")
    parser.add_argument("--backlight",action="store_true",help="Native local light only, F1 and subject")
    parser.add_argument("--faces",type=int,help="Count marked face rectangles, not detected faces")
    parser.add_argument("--reconstruct-region",type=bounded(0,1),nargs=4,action="append",default=[])
    for option in ("plus","guided","subject","hair","fabric","background"):
        parser.add_argument("--"+option+"-region",type=bounded(0,1),nargs=4,action="append",default=[])
    parser.add_argument("--regional-strength",type=bounded(0,1.35),default=1)
    parser.add_argument("--face-ai-authorized",action="store_true")
    parser.add_argument("--diagnose-only",action="store_true")
    parser.add_argument("--detail-region",type=bounded(0,1),nargs=4,action="append",default=[])
    parser.add_argument("--neutral-region",type=bounded(0,1),nargs=4)
    parser.add_argument("--clarity",type=bounded(0,1))
    parser.add_argument("--rolloff",type=bounded(0,1))
    parser.add_argument("--deblock",type=bounded(0,1),default=0)
    parser.add_argument("--deblur",type=bounded(0,1),default=0)
    parser.add_argument("--upscale",type=int,help="Long edge, separate derivative only")
    parser.add_argument("--resample",choices=("lanczos","adaptive"),default="lanczos")
    strategies = parser.add_mutually_exclusive_group()
    strategies.add_argument("--manual",action="store_true",help="Start with a neutral curve")
    strategies.add_argument("--adaptive",action="store_true",help="Run automatic curve before any manual controls")
    parser.add_argument("--protect-region",type=bounded(0,1),nargs=4,action="append",
                        default=[],metavar=("LEFT","TOP","RIGHT","BOTTOM"),
                        help="Protect an entire rectangle, normalized after orientation. Repeat as needed.")
    parser.add_argument("--tone-only-region", type=bounded(0,1), nargs=4, action="append",
                        default=[], metavar=("LEFT","TOP","RIGHT","BOTTOM"),
                        help="Keep tone and color adjustments but skip all texture filters here")
    parser.add_argument("--detail", choices=("auto","night","off"),default=None,
                        help="Adaptive detail, explicit low-light processing, or bypass")
    parser.add_argument("--protect-feather",type=bounded(0,.05),default=.012,
                        help="Outside transition radius as fraction of the shorter edge")
    for name, default in (("exposure", 0), ("contrast", 1), ("saturation", 1),
                          ("gamma", 1), ("denoise", 0), ("sharpen", 0), ("shadows", 0), ("highlights", 0)):
        parser.add_argument("--" + name, type=bounded(-10, 10), default=default)
    for channel in ("red", "green", "blue"):
        parser.add_argument("--" + channel, type=bounded(-10, 10), default=1)
        parser.add_argument("--" + channel + "-curve", type=bounded(-10, 10), default=0)
    parser.add_argument("--shadow-region", type=bounded(0, 1), nargs=4, action="append",
                        default=[], metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
                        help="Normalized region; repeat for multiple regions; omitted = tonal selection")
    parser.add_argument("--shadow-feather", type=bounded(0, .5), default=.15)
    parser.add_argument("--highlight-region", type=bounded(0, 1), nargs=4,
                        action="append", default=[], metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--highlight-feather", type=bounded(0, .5), default=.15)
    parser.add_argument("--max-edge", type=int, default=None)
    parser.add_argument("--comparison-edge", type=int, default=960)
    parser.add_argument("--limit-note", default=DEFAULT_NOTE,
                        help="Concise observed limitation; not a claim of completed visual review")
    numeric = ["exposure","contrast","saturation","gamma","denoise","sharpen",
               "shadows","highlights","red","green","blue","red_curve","green_curve","blue_curve"]
    defaults = {k:parser.get_default(k) for k in numeric}
    parser.set_defaults(**{k:None for k in numeric})
    import sys
    supplied={arg.split("=")[0] for arg in sys.argv[1:]}
    args = parser.parse_args()
    new_regions=args.plus_region+args.guided_region+args.subject_region+args.hair_region+args.fabric_region+args.background_region
    if len(new_regions)>100 or any(x>=r or y>=b for x,y,r,b in new_regions):
        parser.error("Invalid regional coordinates")
    if args.guided_region and (args.workflow!="hibrida" or not args.face_ai_authorized):
        parser.error("F2G requires hybrid workflow and explicit face authorization")
    if args.face_ai_authorized and not args.guided_region:
        parser.error("F2G requires --guided-region")
    if (args.workflow=="documental" or args.upscale is not None) and new_regions:
        parser.error("Use a separate native base for these regional operations")
    if args.diagnose_only and args.output.suffix.lower()!=".json":
        parser.error("Diagnosis requires a new JSON destination")
    custom = (any(getattr(args,k) is not None for k in numeric) or
              args.clarity is not None or args.rolloff is not None or args.neutral_region is not None
              or args.deblock>0 or args.deblur>0)
    if args.max_edge is not None and args.upscale is not None:
        parser.error("Choose reduction or enlargement")
    if args.upscale is not None and (args.protect_region or args.tone_only_region or args.detail_region
                                      or args.workflow=="documental"):
        parser.error("Export protected master first. Enlarge separately without protection claims.")
    if args.workflow=="documental" and (args.max_edge or args.tone_only_region or args.detail_region):
        parser.error("Documental requires native scale and F0 for protected people")
    if args.detail=="off" and (args.deblock or args.deblur or args.clarity):
        parser.error("Incompatible with detail off")
    if args.detail=="off" and (args.denoise or args.sharpen):
        parser.error("Manual texture not allowed with detail off")
    if args.deblur and args.sharpen:
        parser.error("Do not stack sharpening and deblur")
    if args.reconstruct_region and args.workflow!="reconstrutiva":
        parser.error("F3 requires a reconstruction base")
    if args.workflow in ("hibrida","reconstrutiva") and (args.max_edge is not None or args.upscale is not None):
        parser.error("Native base required for compositing")
    regions=args.detail_region+args.reconstruct_region+([args.neutral_region] if args.neutral_region else [])
    if len(args.detail_region)+len(args.reconstruct_region)>100 or any(x>=r or y>=b for x,y,r,b in regions):
        parser.error("Invalid detail or neutral rectangle")
    if args.backlight:
        if (custom or args.adaptive or args.max_edge or args.upscale or args.faces is None or
            args.workflow!="avancada" or args.detail not in (None,"off","auto") or
            args.detail_region or args.plus_region or args.guided_region or args.fabric_region or
            not (args.tone_only_region or args.subject_region)):
            parser.error("Backlight needs native F1 or subject, face count and no other adjustments")
        args.manual=True
        args.detail="off"
    manual,detail_request,reason=execution(args,custom)
    manual_noise=args.denoise is not None
    manual_edges=args.sharpen is not None
    detail_manual = args.denoise is not None or args.sharpen is not None
    if detail_manual and args.detail in ("auto","night"):
        parser.error("Use manual denoise/sharpen or automatic detail, not both")
    auto_profile = not manual and detail_request!="off"
    if len(args.tone_only_region)>100 or any(x>=r or y>=b for x,y,r,b in args.tone_only_region):
        parser.error("Use up to 100 valid tone-only rectangles, left < right and top < bottom")
    for k in numeric:
        if getattr(args,k) is None:
            setattr(args,k,defaults[k])
    if len(args.protect_region)>100 or any(x>=r or y>=b for x,y,r,b in args.protect_region):
        parser.error("Use up to 100 valid protection rectangles with left < right and top < bottom")
    if args.protect_region and args.max_edge is not None:
        parser.error("Exact protection requires original dimensions. Omit --max-edge.")
    limits = LIMITS[args.mode]
    for name in ("exposure", "contrast", "saturation", "gamma", "denoise", "sharpen", "shadows", "highlights"):
        low, high = limits[name]
        if not low <= getattr(args, name) <= high:
            parser.error(f"--{name} in mode {args.mode} must be in [{low}, {high}]")
    for channel in ("red", "green", "blue"):
        for name, key in ((channel, "gain"), (channel + "_curve", "curve")):
            low, high = limits[key]
            if not low <= getattr(args, name) <= high:
                parser.error(f"--{name.replace('_', '-')} outside mode {args.mode} limits")
    for left, top, right, bottom in args.shadow_region:
        if left >= right or top >= bottom:
            parser.error("Shadow regions require left < right and top < bottom")
    if args.shadow_region and not args.shadows:
        parser.error("--shadow-region requires a positive --shadows value")
    for left, top, right, bottom in args.highlight_region:
        if left >= right or top >= bottom:
            parser.error("Highlight regions require left < right and top < bottom")
    if args.highlight_region and not args.highlights:
        parser.error("--highlight-region requires a positive --highlights value")
    if args.max_edge is not None and args.max_edge < 1:
        parser.error("--max-edge must be positive")
    if not 64 <= args.comparison_edge <= 2048:
        parser.error("--comparison-edge must be in [64, 2048]")
    note = " ".join(args.limit_note.split())
    if not note or len(note) > 500:
        parser.error("--limit-note must contain 1 to 500 characters")
    try:
        src = regular(args.source, 50*MIB).resolve()
        dst = check_path(args.output).resolve()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not args.diagnose_only and dst.suffix.lower() != ".png":
        parser.error("Output must be a new PNG")
    report_path = dst.with_suffix(".report.json")
    comparison_path = dst.with_name(dst.stem + ".comparacao.png")
    mask_path = dst.with_name(dst.stem + ".sombras.png") if args.shadows else None
    highlight_path = dst.with_name(dst.stem + ".realces.png") if args.highlights else None
    paths = ([dst, comparison_path, report_path] + ([mask_path] if mask_path else [])
             + ([highlight_path] if highlight_path else []))
    if src in paths or any(p.exists() for p in paths):
        parser.error("Refusing overwrite; choose new output/comparison/report/mask paths")
    if src.stat().st_size > 50 * 1024 * 1024:
        parser.error("Input exceeds 50 MiB")
    with src.open("rb") as stream:
        raw = stream.read(50*MIB + 1)
    if len(raw) > 50 * 1024 * 1024:
        parser.error("Input exceeds 50 MiB")
    if raw[:8] == b"\x89PNG\r\n\x1a\n" and (len(raw) < 25 or raw[24] != 8):
        parser.error("Only 8-bit PNG supported; no silent bit-depth conversion")
    before_hash = hashlib.sha256(raw).hexdigest()
    try:
        opened = Image.open(io.BytesIO(raw), formats=FORMATS)
    except (OSError, ValueError, Image.DecompressionBombError):
        parser.error("Use a supported JPEG, PNG or WebP image")
    with opened as original:
        if original.format not in ("JPEG", "PNG", "WEBP") or original.mode not in ("RGB", "L", "RGBA", "LA"):
            parser.error("Only static 8-bit RGB/L or fully opaque RGBA/LA JPEG/PNG/WebP supported")
        if getattr(original, "n_frames", 1) != 1 or original.width * original.height > 32_000_000:
            parser.error("Only single-frame inputs up to 32 MP supported")
        stored_size = original.size
        input_mode = original.mode
        orientation = original.getexif().get(274, 1)
        if orientation not in range(1, 9):
            parser.error("Invalid EXIF orientation")
        opaque_alpha_removed = original.mode in ("RGBA", "LA")
        if opaque_alpha_removed and original.getchannel("A").getextrema() != (255, 255):
            parser.error("Real transparency requires a compatible editor; no silent flattening")
        if original.mode in ("RGB", "L") and "transparency" in original.info:
            parser.error("Transparency metadata requires a compatible editor")
        working_mode = "RGB" if original.mode == "RGBA" else "L" if original.mode == "LA" else original.mode
        icc = original.info.get("icc_profile")
        try:
            color = validate_srgb(icc, working_mode)
        except ValueError as exc:
            parser.error(str(exc))
        if working_mode == "L" and (args.saturation != 1 or any(
                getattr(args, c) != 1 or getattr(args, c + "_curve") != 0
                for c in ("red", "green", "blue"))):
            parser.error("Color controls require an RGB source")
        original.load()
        before = ImageOps.exif_transpose(original)
        if opaque_alpha_removed:
            before = before.convert(working_mode)
    # Carry only the validated profile when exporting. Suppress inherited PNG EXIF.
    before.info.clear()
    metrics = analyze(before)
    boxes = protected_boxes(before.size,args.protect_region)
    detail_boxes=protected_boxes(before.size,args.detail_region)
    tone_boxes=protected_boxes(before.size,args.tone_only_region)
    groups={"F0":boxes,"F1":tone_boxes,"F2":detail_boxes}
    for kind,option in (("F2+","plus"),("F2G","guided"),("F3","reconstruct"),
                        ("subject","subject"),("fabric","fabric"),("hair","hair"),("background","background")):
        groups[kind]=protected_boxes(before.size,getattr(args,option+"_region"))
    try:
        check_coverage(args.faces,sum((v for k,v in groups.items() if k.startswith("F")),[]),False)
    except ValueError as exc:
        parser.error(str(exc))
    diagnostic=diagnose(before,groups)
    entries=diagnostic["regions"]
    if args.diagnose_only:
        diagnostic.update(sha256=before_hash,size=list(before.size),native=metrics,version=VERSION)
        with dst.open("x",encoding="utf8") as stream:
            json.dump(diagnostic,stream,ensure_ascii=False,indent=2)
        print(json.dumps(dict(diagnosis=str(dst))))
        return
    advanced = args.workflow in ("avancada","hibrida","reconstrutiva")
    strength={"conservador":.60,"equilibrado":1.,"intenso":1.32}[args.mode]
    if manual:
        image, plan = before.copy(), {}
    else:
        image, plan = adaptive(before,metrics,args.mode)
    # Preserve depth in dark scenes by retaining part of the original tonal slope.
    if advanced and not manual and low_light(metrics):
        image=Image.blend(before,image,.74)
        plan["night_curve_mix"]=.74
    balance=None
    if args.neutral_region:
        try:
            image,balance=neutral_balance(image,protected_boxes(image.size,[args.neutral_region])[0],
                                          min(1,strength*.76))
        except ValueError as exc:
            parser.error(str(exc))
    clip_before = clipping(before)
    factor = 2 ** args.exposure
    gains = [args.red, args.green, args.blue] if image.mode == "RGB" else [1]
    curves = [args.red_curve, args.green_curve, args.blue_curve] if image.mode == "RGB" else [0]
    tables = []
    for gain, curve in zip(gains, curves):
        table = []
        for value in range(256):
            x = (value / 255) ** args.gamma
            y = (x + curve * x * (1 - x)) * factor * gain
            table.append(round(255 * max(0, min(1, y))))
        tables.extend(table)
    if custom:
        image = image.point(tables)
    if args.contrast != 1:
        image = ImageEnhance.Contrast(image).enhance(args.contrast)
    if args.saturation != 1 and image.mode == "RGB":
        image = ImageEnhance.Color(image).enhance(args.saturation)
    shadow_mask = None
    if args.shadows:
        image, shadow_mask = lift_shadows(
            image, args.shadows, args.shadow_region, args.shadow_feather)
    highlight_mask = None
    if args.highlights:
        image, highlight_mask = soften_highlights(
            image, args.highlights, args.highlight_region, args.highlight_feather)
    roll=args.rolloff
    if roll is None:
        roll=.54*strength if (advanced and not manual and metrics["p98"]>197
                                and metrics["p50"]<170 and metrics["p98"]-metrics["p2"]>50
                                and not args.highlights) else 0
    image=shoulder(image,roll)
    if not manual and advanced and entries and not args.shadows:
        image=balance_subjects(image,entries,strength)
    if args.backlight:
        from contraluz import correct,verify
        image=correct(before,entries,args.mode)
        reason="backlight_only"
    photometric = image
    grid=diagnostic["grid8"]
    block=args.deblock
    if (not block and advanced and auto_profile and grid>=.65 and "--deblock" not in supplied
            and raw[:2]==b"\xff\xd8"):
        block=min(.48,grid*.16)
    image=deblock(image,block)
    image, detail_info = refine_detail(image,before,metrics,args.mode,detail_request,
                                      not manual_noise, not manual_edges)
    if args.denoise:
        from nitidez_adaptativa import edge_mask
        filtered=Image.blend(image,image.filter(ImageFilter.MedianFilter(3)),args.denoise)
        image=Image.composite(image,filtered,edge_mask(image,0))
    if args.sharpen:
        image = image.filter(ImageFilter.UnsharpMask(
            radius=.7, percent=round(args.sharpen * 100), threshold=3))
    clarity=args.clarity
    if clarity is None:
        clarity=(.64*strength if advanced and detail_request!="off" and not manual
                 and metrics["p98"]-metrics["p2"]>25 else 0)
    if args.deblur:
        from detalhes import recover_edges
        image=recover_edges(image,args.deblur)
    image=local_contrast(image,clarity)
    # F2 retains structure and limits cumulative texture changes to +/-12 per channel.
    regional=bool(advanced and auto_profile and args.regional_strength and not manual_edges
                  and any(e["kind"] in ("F2+","F2G","subject","hair","fabric","background") for e in entries))
    if entries:
        image=regional_texture(photometric,image,entries,args.mode,args.regional_strength,regional)
    if detail_boxes:
        upper=photometric.point([min(255,x+12) for x in range(256)]*len(image.getbands()))
        lower=photometric.point([max(0,x-12) for x in range(256)]*len(image.getbands()))
        limited=ImageChops.darker(upper,ImageChops.lighter(lower,image))
        image=restore_regions(limited,image,detail_boxes,args.protect_feather)
        del upper,lower,limited
    if tone_boxes and image is not photometric:
        image = restore_regions(photometric,image,tone_boxes,args.protect_feather)
    if tone_boxes:
        for box in tone_boxes:
            if image.crop(box).tobytes()!=photometric.crop(box).tobytes():
                raise RuntimeError("Tone-only area changed in detail stage")
    del photometric
    image = restore_regions(before,image,boxes,args.protect_feather)
    backlight=verify(before,image,entries) if args.backlight else None
    change = difference_stats(before,image)
    quality=quality_report(before,image,change)
    local_review=evaluate(before,image,entries)
    stages=audit(args,manual,reason,detail_info,regional,grid,block,clarity,roll)
    stages["noise_override"]=manual_noise
    stages["edge_override"]=manual_edges
    stages["denoise_amount"]=args.denoise
    stages["sharpen_amount"]=args.sharpen
    stages["source_grid8"]=grid
    output_size = before.size
    if args.upscale is not None:
        try:
            image=enlarge(image,args.upscale,args.resample)
        except ValueError as exc:
            parser.error(str(exc))
        output_size=image.size
    if args.max_edge is not None and max(output_size) > args.max_edge:
        scale = args.max_edge / max(output_size)
        output_size = tuple(max(1, round(v * scale)) for v in output_size)
        image = image.resize(output_size, Image.Resampling.LANCZOS)
    clip_after = clipping(image)
    threshold = {"conservador":.005,"equilibrado":.01,"intenso":.02}[args.mode]
    bounds_start,bounds_end = channel_clip(before),channel_clip(image)
    if any(end-start > threshold for u,v in zip(bounds_start,bounds_end)
           for start,end in zip(u,v)):
        parser.error("New channel clipping exceeds mode limit; reduce adjustments")
    if image.size != output_size or image.mode != before.mode or digest(src) != before_hash:
        raise RuntimeError("Integrity invariant failed")
    if change["status"]=="unchanged":
        note = "Sem alteração de pixels antes da exportação. Rever o diagnóstico."
    comparison = make_comparison(before, image, args.mode, note, args.comparison_edge)
    report = {
        "reconstruct_regions_pixels_xyxy_exclusive":protected_boxes(before.size,args.reconstruct_region),
        "backlight":backlight, "workflow":args.workflow, "quality":quality,"regional":local_review,
        "audit":stages, "plus_regions_pixels_xyxy_exclusive":groups["F2+"],
        "guided_regions_pixels_xyxy_exclusive":groups["F2G"],
        "stage":"conventional_base" if args.workflow in ("hibrida","reconstrutiva") else "conventional",
        "detail_regions_pixels_xyxy_exclusive":detail_boxes,
        "texture_limit_before_higher_priority_protections":12 if detail_boxes else None,
        "controls":{"clarity":clarity,"rolloff":roll,"white_balance":balance,
                    "deblock":block,"deblur":args.deblur},
        "processor": f"coyote-photos-conventional-{VERSION}", "mode": args.mode,
        "method": "manual" if manual else ("adaptive+manual" if custom else "adaptive"), "adaptive_plan":plan,
        "tone_only_pre_resize_verified":True if tone_boxes else None,
        "detail": detail_info, "tone_only_regions_pixels_xyxy_exclusive":tone_boxes,
        "source_tones":metrics,"output_tones":analyze(image),
        "changes_before_resize":change,
        "protected_regions_pixels_xyxy_exclusive":boxes,
        "protected_export_verified":True if boxes else None,
        "clipping_channels_before":bounds_start,"clipping_channels_after":bounds_end,
        "generative": False, "source_sha256": before_hash, "source_unchanged": True,
        "stored_source_size_pixels": list(stored_size),
        "source_mode": input_mode, "opaque_alpha_removed": opaque_alpha_removed,
        "exif_orientation": orientation, "orientation_normalized": orientation != 1,
        "source_size_pixels": list(before.size), "size_pixels": list(output_size),
        "resized": output_size != before.size,
        "resampling": (args.resample if args.upscale else "LANCZOS") if output_size != before.size else None,
        "color": color, "output_format": "PNG",
        "parameters": {k: v for k, v in vars(args).items() if k not in ("source", "output")},
        "clipping_before": clip_before, "clipping_after": clip_after,
        "new_clipping_limit_per_channel_fraction": threshold,
        "shadow_highlight_protection": "Shadow stage only: zero lift at peak channel >=244; "
            "black unchanged; optional feathered regions. Other controls can affect highlights.",
        "highlight_mask": highlight_path.name if highlight_path else None,
        "highlights_note": "Tonal softening only; clipped detail cannot be reconstructed.",
        "shadow_mask": mask_path.name if mask_path else None,
        "comparison": comparison_path.name, "limit_statement": note,
        "visual_review": "PENDING: inspect comparison and original-resolution faces/hands/marks/text/scene",
        "metadata": "ICC preserved when validated sRGB; no EXIF/GPS or other ancillary metadata copied.",
    }
    created = []
    try:
        with ExitStack() as stack:
            streams = {}
            for p in paths:
                streams[p] = stack.enter_context(p.open("xb"))
                created.append(p)
            kwargs = {"icc_profile": icc} if icc else {}
            image.save(streams[dst], format="PNG", **kwargs)
            comparison.save(streams[comparison_path], format="PNG", **kwargs)
            if shadow_mask is not None:
                shadow_mask.save(streams[mask_path], format="PNG")
            if highlight_mask is not None:
                highlight_mask.save(streams[highlight_path], format="PNG")
            for p in paths:
                if p != report_path:
                    streams[p].flush()
                    os.fsync(streams[p].fileno())
            report["output_sha256"] = digest(dst)
            streams[report_path].write(json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8"))
            streams[report_path].flush()
            os.fsync(streams[report_path].fileno())
        for p in paths:
            if p.suffix.lower() == ".png":
                with Image.open(p, formats=("PNG",)) as check:
                    check.verify()
        if digest(dst) != report["output_sha256"]:
            raise RuntimeError("Output changed after writing")
        with Image.open(dst, formats=("PNG",)) as check:
            check.load()
            if ImageChops.difference(check,image).getbbox() is not None:
                raise RuntimeError("Decoded pixels differ from processed copy")
            if check.getexif() or check.info.get("exif"):
                raise RuntimeError("Unexpected EXIF in output")
            for box in boxes:
                if check.crop(box).tobytes()!=before.crop(box).tobytes():
                    raise RuntimeError("Pixels changed in protected area")
            if (check.size != output_size or check.mode != before.mode
                    or check.info.get("icc_profile") != icc):
                raise RuntimeError("Export invariant failed")
        with Image.open(comparison_path, formats=("PNG",)) as check:
            check.load()
        if digest(src) != before_hash:
            raise RuntimeError("Original changed")
    except Exception:
        for p in created:
            p.unlink(missing_ok=True)
        raise
    print(json.dumps({"output": str(dst), "comparison": str(comparison_path),
                      "report": str(report_path), "highlight_mask": str(highlight_path) if highlight_path else None,
                      "shadow_mask": str(mask_path) if mask_path else None,
                      "method":report["method"],"change":change,"protected_count":len(boxes),
                      "mode": args.mode, "size_pixels": list(output_size),
                      "limit_statement": note, "source_unchanged": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
