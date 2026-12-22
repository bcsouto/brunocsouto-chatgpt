from PIL import ImageChops,ImageStat
from metricas import measure,ssim


def evaluate(before,after,entries):
    if before.size!=after.size or before.mode!=after.mode:
        raise ValueError("Regional evaluation requires native matching frames")
    results=[]
    for e in entries:
        a,b=(i.crop(e["box"]) for i in (before,after))
        p=e["source"]
        q=measure(b)
        diff=ImageChops.difference(a,b)
        changed=bool(diff.getbbox())
        similarity=ssim(a,b)
        flags=[]
        if e["kind"]=="F0":
            if changed:
                raise ValueError("Protected pixels changed")
        else:
            if e["kind"]=="hair" and (q["mean"]-p["mean"]>12 or q["highlights"]-p["highlights"]>.035):
                flags.append("hair_lift")
            if q["clipped"]-p["clipped"]>.012:
                flags.append("local_clipping")
            if similarity<.78:
                flags.append("check_structure")
            if q["saturation"]>p["saturation"]+26:
                flags.append("check_color")
            if q["flat_residual"]>p["flat_residual"]+1:
                flags.append("noise_increase")
            if q["laplacian_variance"]>p["laplacian_variance"]*2.1+20:
                flags.append("possible_halo")
            if q["sobel"]<.85*p["sobel"] and p["sobel"]>2:
                flags.append("texture_loss")
            if "shadow" in e["targets"] and q["mean"]<min(100,p["mean"]+3):
                flags.append("weak_lift")
            if "edge" in e["targets"] and e["kind"] not in ("F1","background") and q["sobel"]<p["sobel"]*1.025:
                flags.append("weak_detail")
            if not changed and e["targets"]:
                flags.append("unchanged_target")
        results.append(dict(**e,output=q,ssim=similarity,flags=flags,
                       mean_absolute_difference=round(max(ImageStat.Stat(diff).mean),4)))
    return results
