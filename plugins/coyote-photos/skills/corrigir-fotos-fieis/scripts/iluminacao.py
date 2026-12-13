from PIL import Image, ImageChops, ImageDraw, ImageFilter
from detalhes import add_luma
from diagnostico import smoothstep


def interior(size,frac=.08):
    r=max(1,round(min(size)*frac))
    mask=Image.new("L",size,0)
    if min(size)>2*r+2:
        ImageDraw.Draw(mask).rectangle((r,r,size[0]-r-1,size[1]-r-1),fill=255)
        mask=mask.filter(ImageFilter.GaussianBlur(max(.6,r*.52)))
    return mask


def balance_subjects(image,entries,strength):
    """Bounded lift in underlit subjects. Overlaps take max, never additive."""
    from PIL import ImageStat
    mask=Image.new("L",image.size,0)
    for e in entries:
        if e["kind"] not in ("F2+","F2G","subject") or "shadow" not in e["targets"]:
            continue
        b=e["box"]
        y=image.crop(b).convert("L")
        level=ImageStat.Stat(y).mean[0]
        amount=max(0,min(14,(112-level)*.32))*strength
        if amount<1:
            continue
        patch=y.point([round(min(16,amount)*smoothstep(i/30)*(1-smoothstep((i-72)/100))) for i in range(256)])
        patch=ImageChops.multiply(interior(y.size),patch)
        mask.paste(ImageChops.lighter(mask.crop(b),patch),b)
        e["local_lift_max"]=patch.getextrema()[1]
    return add_luma(image,mask.point([min(255,i+128) for i in range(256)])) if mask.getbbox() else image
