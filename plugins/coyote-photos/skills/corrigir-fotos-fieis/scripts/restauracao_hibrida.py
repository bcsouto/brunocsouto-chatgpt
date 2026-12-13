"""Contribute only a narrow band of candidate luma within explicitly authorized F2G."""
from PIL import Image, ImageChops, ImageFilter, ImageStat, ImageDraw
from metricas import ssim
from detalhes import add_luma
from nitidez_adaptativa import edge_mask


def facial_detail(base,candidate,mask,areas):
    if not areas or base.mode!=candidate.mode or base.size!=candidate.size:
        raise ValueError("F2G requires matching inputs and declared F2G regions")
    if mask.mode!="L" or mask.size!=base.size or not mask.getbbox():
        raise ValueError("Use a native mask")
    allowed=Image.new("L",base.size)
    for b in areas:
        allowed.paste(255,b)
    if ImageChops.subtract(mask,allowed).getbbox():
        raise ValueError("Mask exceeds explicit F2G bounds")
    out=base.copy()
    for box in areas:
        if not mask.crop(box).getbbox():
            continue
        a,b=base.crop(box),candidate.crop(box)
        if min(a.size)<24:
            raise ValueError("Insufficient face sample for guarded transfer")
        ya,yb=a.convert("L"),b.convert("L")
        if ssim(ya,yb)<.90:
            raise ValueError("Candidate structure needs realignment")
        blur=ImageFilter.GaussianBlur(1.1)
        def residual(y):
            return ImageChops.subtract(y,y.filter(blur),offset=128)
        diff=ImageChops.subtract(residual(yb),residual(ya),offset=128)
        delta=diff.point([128+round(max(-5,min(5,(x-128)*.46))) for x in range(256)])
        safe=Image.composite(add_luma(a,delta),a,edge_mask(a,1))
        out.paste(safe,box)
    return out
