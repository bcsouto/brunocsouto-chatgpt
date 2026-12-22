from PIL import ImageChops, Image


def bounded(photo,treated,cap):
    bands=len(photo.getbands())
    upper=photo.point([min(255,x+cap) for x in range(256)]*bands)
    lower=photo.point([max(0,x-cap) for x in range(256)]*bands)
    return ImageChops.darker(upper,ImageChops.lighter(lower,treated))


def enforce_limits(photo,im,entries):
    out=im.copy()
    checks=[]
    for e in entries:
        if e["kind"] not in ("F2+","F2G"):
            continue
        b=e["box"]
        cap=e["plan"]["cap"]
        out.paste(bounded(photo.crop(b),out.crop(b),cap),b)
        checks.append((b,cap))
    for b,cap in checks:
        if max(band.getextrema()[1] for band in ImageChops.difference(photo.crop(b),out.crop(b)).split())>cap:
            raise ValueError("Local texture limit exceeded")
    return out
