"""Combine an explicitly authorized candidate with a verified native base."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageChops
from correcao_convencional import digest, validate_srgb, VERSION
from protecao import strict_composite
from validacao import quality_report, difference_stats, channel_clip
from comparacao import make_comparison


def read_native(path, size, mask=False):
    if path.stat().st_size > 160*1024*1024:
        raise ValueError("Oversized input")
    with path.open("rb") as stream:
        h=stream.read(25)
    if h[:8]==b"\x89PNG\r\n\x1a\n" and (len(h)!=25 or h[24]!=8):
        raise ValueError("Use 8-bit inputs")
    with Image.open(path) as im:
        if (im.format not in ("PNG","JPEG","WEBP") or im.mode not in ("RGB","L")
                or getattr(im,"n_frames",1)!=1 or "transparency" in im.info
                or im.width*im.height>32_000_000 or im.getexif().get(274,1) not in range(1,9)):
            raise ValueError("Invalid image format or transparency")
        if mask and (im.format!="PNG" or im.mode!="L" or im.getexif().get(274,1)!=1):
            raise ValueError("Use an oriented, 8-bit L PNG mask")
        if not mask:
            validate_srgb(im.info.get("icc_profile"),im.mode)
        copy=ImageOps.exif_transpose(im)
        if list(copy.size)!=list(size):
            raise ValueError("Alignment required. No automatic resize or crop")
        copy.info.clear()
        return copy


def combine(basepath, candidatepath, maskpath, dst, operation):
    reportpath=basepath.with_suffix(".report.json")
    record=json.loads(reportpath.read_text(encoding="utf8"))
    if (record["processor"]!="coyote-photos-conventional-"+VERSION or
            record["stage"]!="conventional_base" or record["resized"] or
            record["output_sha256"]!=digest(basepath)):
        raise ValueError("Choose a verified native hybrid/reconstruction base")
    size=record["size_pixels"]
    base=read_native(basepath,size)
    candidate=read_native(candidatepath,size)
    mask=read_native(maskpath,size,True)
    locked=sum((record[k+"_regions_pixels_xyxy_exclusive"] for k in
                ("protected","tone_only","detail","plus")),[])
    if operation not in ("colorize","repair","reconstruct","facial-detail"):
        raise ValueError("Unknown operation")
    g=record["guided_regions_pixels_xyxy_exclusive"]
    if operation=="facial-detail":
        from restauracao_hibrida import facial_detail
        candidate=facial_detail(base,candidate,mask,g)
    else:
        locked+=g
    if operation!="reconstruct":
        locked+=record["reconstruct_regions_pixels_xyxy_exclusive"]
    if operation=="reconstruct" and record["workflow"]!="reconstrutiva":
        raise ValueError("Reconstruction requires its own authorized base")
    if operation=="repair" and not mask.histogram()[0]:
        raise ValueError("Local repair requires an exterior")
    if operation=="colorize":
        if candidate.mode!="RGB" or (base.mode=="L" and record["protected_regions_pixels_xyxy_exclusive"]):
            raise ValueError("Colorization needs RGB candidate and a separate base without grayscale F0")
        # Use only candidate chroma. Keep native lightness as far as the RGB gamut permits.
        y=base.convert("L")
        if base.mode=="RGB" and any(ImageChops.difference(c,y).getextrema()[1]>3 for c in base.split()):
            raise ValueError("Colorization requires monochrome source")
        base=base.convert("RGB")
        _,cb,cr=candidate.convert("YCbCr").split()
        candidate=Image.merge("YCbCr",(y,cb,cr)).convert("RGB")
    if base.mode=="L":
        candidate=candidate.convert("L")
    out=strict_composite(base,candidate,mask,locked)
    from avaliacao_regional import evaluate
    from metricas import measure
    entries=record["regional"]
    checks=evaluate(base,out,[dict(kind=e["kind"],box=e["box"],index=e["index"],
                          source=measure(base.crop(e["box"])),targets=e["targets"]) for e in entries])
    change=difference_stats(base,out)
    if not change["changed_pixels"]:
        raise ValueError("Empty edit")
    cap={"intenso":.02,"equilibrado":.01,"conservador":.005}[record["mode"]]
    if any(f-e>cap for a,b in zip(channel_clip(base),channel_clip(out))
           for e,f in zip(a,b)):
        raise ValueError("Excessive new clipping")
    paths=[dst,dst.with_suffix(".report.json"),dst.with_suffix(".comparacao.png")]
    if dst.suffix.lower()!=".png" or any(p.exists() for p in paths):
        raise ValueError("Choose a new PNG and fresh companion paths")
    with Image.open(basepath) as source:
        icc=source.info.get("icc_profile")
    info=dict(regional=checks,version=VERSION,generative=True,method=operation,base_sha256=digest(basepath),
              source_sha256=record["source_sha256"],candidate_sha256=digest(candidatepath),
              mask_sha256=digest(maskpath),locked=locked,changes_from_base=change,
              quality=quality_report(base,out,change),visual_review="PENDING",
              scope="Against base only. No automatic identity check.")
    created=[]
    try:
        with dst.open("xb") as file:
            created.append(dst)
            out.save(file,"PNG",icc_profile=icc)
        with Image.open(dst) as check:
            if (check.size!=out.size or check.mode!=out.mode or check.info.get("icc_profile")!=icc or
                    ImageChops.difference(check,out).getbbox() or check.getexif()):
                raise ValueError("Export mismatch")
        info.update(output_sha256=digest(dst),locked_and_exterior_verified=True)
        with paths[2].open("xb") as file:
            created.append(paths[2])
            make_comparison(base,out,operation,"Base e variante com IA. Conferir áreas editadas.",960).save(file,"PNG")
        with paths[1].open("x",encoding="utf8") as file:
            created.append(paths[1])
            json.dump(info,file,indent=2)
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return info


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("base","candidate","mask","output"):
        parser.add_argument(k,type=Path)
    parser.add_argument("--authorized",choices=("repair","reconstruct","colorize","facial-detail"),required=True)
    a=parser.parse_args()
    try:
        print(json.dumps(combine(a.base,a.candidate,a.mask,a.output,a.authorized)))
    except (KeyError,ValueError,OSError) as exc:
        parser.error(str(exc))
