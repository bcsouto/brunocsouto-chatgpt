"""Resample a derivative only. Never label interpolation as AI."""
from PIL import Image, ImageFilter, ImageChops


def enlarge(im,edge,method):
    if edge<=max(im.size) or edge>8192:
        raise ValueError("Use a larger long edge up to 8192 pixels")
    size=tuple(max(1,round(n*edge/max(im.size))) for n in im.size)
    if size[0]*size[1]>52_000_000:
        raise ValueError("Derivative exceeds 52 MP")
    out=im.resize(size,Image.Resampling.LANCZOS)
    if method=="adaptive":
        # Limit sharpened pixels to the immediate range of the resampled image.
        for y in range(0,out.height,384):
            b=min(out.height,y+384)
            top=max(0,y-10)
            tile=im.resize((size[0],min(size[1],b+10)-top),Image.Resampling.LANCZOS,
                           box=(0,top*im.height/size[1],im.width,min(size[1],b+10)*im.height/size[1]))
            sharp=tile.filter(ImageFilter.UnsharpMask(1.1,38,4))
            safe=ImageChops.lighter(tile.filter(ImageFilter.MinFilter(3)),
                                   ImageChops.darker(tile.filter(ImageFilter.MaxFilter(3)),sharp))
            out.paste(safe.crop((0,y-top,size[0],b-top)),(0,y))
    return out
