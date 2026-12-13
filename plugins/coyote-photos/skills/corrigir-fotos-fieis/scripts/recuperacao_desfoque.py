from PIL import ImageFilter, ImageChops
from diagnostico import smoothstep
from detalhes import add_luma

def recover_edges(im,amount):
    """One bounded residual correction for slight blur, no inverse motion model."""
    y=im.convert('L')
    sm=y.filter(ImageFilter.GaussianBlur(1.45))
    d=ImageChops.subtract(y,sm,offset=128)
    correction=d.point([128+round(amount*max(-7,min(7,(v-128)*.65))*
                                 smoothstep((abs(v-128)-2)/6)) for v in range(256)])
    boosted=add_luma(im,correction)
    return ImageChops.darker(im.filter(ImageFilter.MaxFilter(3)),
                             ImageChops.lighter(im.filter(ImageFilter.MinFilter(3)),boosted))
