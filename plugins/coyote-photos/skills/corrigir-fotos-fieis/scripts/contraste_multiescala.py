from PIL import ImageFilter, ImageChops
from detalhes import add_luma


def bandpass(y,radius,weight,cap,threshold=0):
    diff=ImageChops.subtract(y,y.filter(ImageFilter.GaussianBlur(radius)),offset=128)
    def step(i):
        d=i-128
        return 128+round(max(-cap,min(cap,(1 if d>0 else -1)*max(0,abs(d)-threshold)*weight)))
    return diff.point([step(i) for i in range(256)])


def meso_contrast(im,gain):
    y=im.convert("L").filter(ImageFilter.GaussianBlur(1.15))
    small=bandpass(y,3.3,gain*.32,5,1)
    broad=bandpass(y,max(5,min(20,min(im.size)*.055)),gain*.14,5,2)
    return add_luma(im,ImageChops.add(small,broad,offset=-128))
