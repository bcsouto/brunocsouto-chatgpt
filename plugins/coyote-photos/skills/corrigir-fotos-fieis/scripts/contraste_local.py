"""Contrast in luminance, with bounded corrections at both ends."""
from PIL import ImageChops, ImageFilter
from detalhes import add_luma
from diagnostico import smoothstep


def shoulder(im,amount):
    # Only compress the top of the neutral luminance range. No highlight synthesis.
    if not amount:
        return im
    y=im.convert("L")
    table=[128-round(24*amount*smoothstep((v-170)/85)) for v in range(256)]
    return add_luma(im,y.point(table))


def local_contrast(im,amount):
    if not amount or min(im.size)<16:
        return im
    y=im.convert("L")
    guide=y.filter(ImageFilter.GaussianBlur(1.35))
    radius=max(3,min(40,min(im.size)*.018))
    # A soft base reduces amplification of sensor noise.
    diff=ImageChops.subtract(guide,guide.filter(ImageFilter.GaussianBlur(radius)),offset=128)
    delta=diff.point([128+round(max(-15,min(15,(v-128)*.42))*amount*
                                  (1-.80*smoothstep((abs(v-128)-37)/50)))
                      for v in range(256)])
    usable=y.point([round(255*smoothstep((v-12)/54)*(1-smoothstep((v-185)/55)))
                    for v in range(256)])
    # Fade near channel endpoints to protect saturated fabrics and coloured lights.
    for band in im.split():
        usable=ImageChops.darker(usable,band.point([
            round(255*min(1,v/18,(255-v)/18)) for v in range(256)]))
    from PIL import Image
    return Image.composite(add_luma(im,delta),im,usable)
