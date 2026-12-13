"""Engineering indicators only. No face recognition or reference-free quality claims."""
import math
from PIL import Image, ImageStat, ImageChops, ImageFilter
from detalhes import detail_estimate


def measure(img):
    y=img.convert("L")
    noise,chroma=detail_estimate(img)
    stat=ImageStat.Stat(y)
    def kernel(coeff,scale):
        a=y.filter(ImageFilter.Kernel((3,3),coeff,scale,128))
        return a.crop((1,1,y.width-1,y.height-1))
    lap=grad=0.
    if min(y.size)>4:
        lap=ImageStat.Stat(kernel((0,1,0,1,-4,1,0,1,0),4)).var[0]*16
        gx=kernel((-1,0,1,-2,0,2,-1,0,1),8)
        gy=kernel((-1,-2,-1,0,0,0,1,2,1),8)
        grad=sum(ImageStat.Stat(q.point([abs(i-128) for i in range(256)])).mean[0] for q in (gx,gy))
    h=y.histogram()
    n=y.width*y.height
    sat=ImageStat.Stat(img.convert("HSV").getchannel(1)).mean[0] if img.mode=="RGB" else 0
    data=dict(mean=stat.mean[0],contrast=stat.stddev[0],laplacian_variance=lap,
              sobel=grad,entropy=y.entropy(),flat_residual=noise,chroma_residual=chroma,
              shadows=sum(h[:64])/n,highlights=sum(h[235:])/n,
              saturation=sat,clipped=(h[0]+h[-1])/n)
    return {k:round(v,5) for k,v in data.items()}


def ssim(a,b):
    """Mean of local SSIM estimates, 8x8 disjoint windows; at most 256 pixels per side."""
    if a.size!=b.size:
        raise ValueError("Unaligned sizes")
    small=[]
    for im in (a,b):
        y=im.convert("L")
        y.thumbnail((256,256),Image.Resampling.LANCZOS)
        small.append(y)
    w,h=small[0].size
    pixels=[list(y.tobytes()) for y in small]
    total=0
    for j in range(0,h,8):
        for i in range(0,w,8):
            ids=[r*w+c for r in range(j,min(h,j+8)) for c in range(i,min(w,i+8))]
            x,z=([p[k] for k in ids] for p in pixels)
            n=len(x)
            u,v=sum(x)/n,sum(z)/n
            vx=sum((q-u)**2 for q in x)/n
            vz=sum((q-v)**2 for q in z)/n
            cov=sum((q-u)*(r-v) for q,r in zip(x,z))/n
            total+=n*(2*u*v+6.5025)*(2*cov+58.5225)/((u*u+v*v+6.5025)*(vx+vz+58.5225))
    return round(total/(w*h),6)


def grid_evidence(img):
    """Aligned 8-pixel discontinuities versus nearby differences on native samples."""
    y=img.convert("L")
    if min(y.size)<48:
        return 0.
    values=[]
    for block in (y.crop((0,0,min(512,y.width),min(512,y.height))),):
        for q in (block,block.transpose(Image.Transpose.TRANSPOSE)):
            a=q.load()
            pairs=[(abs(a[x,j]-a[x-1,j]),(abs(a[x-1,j]-a[x-2,j])+abs(a[x+1,j]-a[x,j]))/2)
                   for j in range(0,q.height,2) for x in range(8,q.width-1,8)
                   if max(a[x+k,j] for k in (-2,-1,0,1))-min(a[x+k,j] for k in (-2,-1,0,1))<26]
            if len(pairs)>48:
                values.append(sum(x-z for x,z in pairs)/len(pairs))
    return round(max(0,min(values)),3) if len(values)==2 else 0.
