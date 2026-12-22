"""Luz seletiva em retângulos verificados. Sem detecção ou geração."""
from PIL import Image, ImageChops, ImageStat
from iluminacao import interior
from detalhes import add_luma
from diagnostico import smoothstep

def correct(image, entries, mode):
    limit={"conservador":14,"equilibrado":24,"intenso":33}[mode]
    lift=Image.new("L",image.size,0)
    regions=[]
    for e in entries:
        if e["kind"] not in ("subject","F1"):
            continue
        box=e["box"]
        tile=image.crop(box)
        y=tile.convert("L")
        median=ImageStat.Stat(y).median[0]
        noise=e["source"]["flat_residual"]
        gain=min(limit,max(0,(123-median)*.48))/(1+.06*max(0,noise-3))
        lut=[round(gain*smoothstep(i/26)*(1-smoothstep((i-75)/98))) for i in range(256)]
        mask=ImageChops.multiply(y.point(lut),interior(tile.size,.10))
        # Avoid channel clipping, including saturated colors with low luminance.
        for channel in tile.split():
            mask=ImageChops.darker(mask,channel.point([max(0,249-i) for i in range(256)]))
        lift.paste(ImageChops.lighter(mask,lift.crop(box)),box)
        regions.append((e,median))
    if not regions:
        raise ValueError("Mark a subject or F1 region before backlight correction")
    for e in entries:
        if e["kind"] in ("hair","F0","background"):
            lift.paste(0,tuple(e["box"]))
    for e,median in regions:
        e["median_before"]=median
        e["local_lift_max"]=lift.crop(e["box"]).getextrema()[1]
    return add_luma(image,lift.point([min(255,128+i) for i in range(256)]))

def verify(before,after,entries):
    if before.mode!=after.mode or before.size!=after.size:
        raise ValueError("Backlight requires matching native frames")
    delta=ImageChops.difference(before,after)
    remaining=delta.copy()
    black=0 if before.mode=="L" else (0,0,0)
    for e in entries:
        b=tuple(e["box"])
        if e["kind"] in ("subject","F1"):
            remaining.paste(black,b)
        elif e["kind"] in ("hair","background","F0") and delta.crop(b).getbbox():
            raise ValueError("Excluded region changed")
    if remaining.getbbox():
        raise ValueError("Pixels changed outside subject")
    return dict(outside_unchanged=True,exclusions_unchanged=True,peak=max(band.getextrema()[1] for band in delta.split()))
