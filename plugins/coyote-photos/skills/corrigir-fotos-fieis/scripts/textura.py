from PIL import Image, ImageChops, ImageFilter
from planejamento import texture_plan
from iluminacao import interior
from contraste_multiescala import meso_contrast
from nitidez_adaptativa import sharpen,edge_mask
from protecao_facial import enforce_limits


def regional_texture(photo,im,entries,mode,boost,enabled):
    result=im.copy()
    # Always work from immutable crops to avoid stacking at intersections.
    for kind in ("background","subject","fabric","hair","F2+","F2G"):
        for entry in entries:
            if entry["kind"]!=kind:
                continue
            plan=texture_plan(entry,mode,boost)
            entry["plan"]=plan
            if not enabled or not plan["gain"]:
                entry["regional_stage"]="off" if not enabled else "low_signal"
                continue
            box=entry["box"]
            original=photo.crop(box)
            native=im.crop(box)
            g=plan["gain"]
            if kind in ("F2+","F2G"):
                # Do not stack two full-strength sharpening stages on skin.
                # Dampen weak, block-like texture while keeping prominent edges.
                mask=edge_mask(original,plan["noise"]+1)
                flat=original.filter(ImageFilter.GaussianBlur(.68))
                quiet=Image.blend(original,flat,min(.58,.25+plan["noise"]*.055))
                base=Image.composite(original,quiet,mask)
                native=Image.blend(base,native,.40)
                g*=.78
                plan["gain"]=round(g,4)
                original=base
            if plan["noise"]>=3:
                smoothed=original.filter(ImageFilter.GaussianBlur(.62))
                keep=edge_mask(original,plan["noise"])
                flat=Image.blend(original,smoothed,min(.55,.08*plan["noise"]))
                original=Image.composite(original,flat,keep)
            enhanced=sharpen(meso_contrast(native,g),original,plan)
            weight=interior(native.size,.055)
            result.paste(Image.composite(enhanced,native,weight),box)
            entry["regional_stage"]="multiscale"
    return enforce_limits(photo,result,entries)
