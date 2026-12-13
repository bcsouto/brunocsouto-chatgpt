import math
from PIL import Image, ImageDraw, ImageFilter

def protected_boxes(size, regions):
    w,h = size
    return [(math.floor(x*w), math.floor(y*h), math.ceil(r*w), math.ceil(b*h))
            for x,y,r,b in regions]


def restore_regions(before, edited, boxes, feather):
    if not boxes:
        return edited
    # Blur an expanded copy, then explicitly restore every pixel in each core.
    combined = Image.new("L", before.size, 0)
    draw = ImageDraw.Draw(combined)
    radius = round(feather*min(before.size))
    for x,y,r,b in boxes:
        margin = 2*radius
        draw.rectangle((x-margin,y-margin,r-1+margin,b-1+margin),fill=255)
    if radius:
        combined = combined.filter(ImageFilter.GaussianBlur(radius))
    result = Image.composite(before,edited,combined)
    for box in boxes:
        result.paste(before.crop(box),box)
    return result



def check_coverage(count, boxes, expected):
    if count is not None and (count < 0 or count != len(boxes) or len(set(boxes))!=count):
        raise ValueError("Expected one distinct rectangle per indicated face")
    if expected and not boxes:
        raise ValueError("Select protected regions before claiming facial protection")


def strict_composite(base, candidate, mask, locked=()):
    """An L mask defines allowed contribution. Zero and locks are bit exact."""
    from PIL import ImageChops
    if (base.size != candidate.size or mask.size != base.size or mask.mode != 'L'
            or base.mode != candidate.mode or mask.getbbox() is None):
        raise ValueError("Invalid mask or mismatched candidate")
    m = mask.copy()
    for box in locked:
        m.paste(0,box)
    if not m.getbbox():
        raise ValueError("Nothing remains inside the authorized mask")
    out = Image.composite(candidate,base,m)
    forbidden = m.point([255]+[0]*255)
    delta = ImageChops.difference(base,out)
    if any(ImageChops.multiply(b,forbidden).getbbox() for b in delta.split()):
        raise ValueError("Leak outside authorized region")
    return out
