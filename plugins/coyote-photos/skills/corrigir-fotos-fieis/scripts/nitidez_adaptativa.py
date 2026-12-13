from PIL import ImageChops, ImageFilter, Image
from diagnostico import smoothstep
from detalhes import add_luma
from contraste_multiescala import bandpass


def edge_mask(im,noise):
    y=im.convert("L")
    guide=y.filter(ImageFilter.GaussianBlur(.85))
    span=ImageChops.subtract(guide.filter(ImageFilter.MaxFilter(3)),guide.filter(ImageFilter.MinFilter(3)))
    structure=span.point([round(255*smoothstep((v-3-noise*1.25)/15)*(1-smoothstep((v-65)/70)))
                          for v in range(256)])
    usable=y.point([round(255*smoothstep((v-7)/35)*(1-smoothstep((v-201)/45))) for v in range(256)])
    return ImageChops.multiply(structure,usable)


def sharpen(im,source,plan):
    y=source.convert("L")
    delta=bandpass(y,1.03,plan["gain"]*.78,10,max(1,plan["noise"]*1.2))
    candidate=add_luma(im,delta)
    low=source.filter(ImageFilter.MinFilter(3))
    high=source.filter(ImageFilter.MaxFilter(3))
    bounded=ImageChops.lighter(low,ImageChops.darker(high,candidate))
    return Image.composite(bounded,im,edge_mask(source,plan["noise"]))
