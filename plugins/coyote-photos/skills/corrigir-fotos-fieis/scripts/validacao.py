from PIL import ImageChops, ImageFilter, ImageStat

def difference_stats(a,b):
    diff = ImageChops.difference(a,b)
    peak = diff.getchannel(0)
    for index in range(1,len(diff.getbands())):
        peak = ImageChops.lighter(peak,diff.getchannel(index))
    hist = peak.histogram()
    count = sum(hist)
    changed = count-hist[0]
    share = sum(hist[5:])/count
    return {"changed_pixels":changed, "pixels_total":count,
            "share_max_delta_ge_5":round(share,6),
            "mean_max_delta":round(sum(i*n for i,n in enumerate(hist))/count,3),
            "status": "unchanged" if not changed else
                      "small_or_local" if share < .05 else "review_required"}


def channel_clip(im):
    n = im.width*im.height
    return [(h[0]/n,h[-1]/n) for h in (band.histogram() for band in im.split())]



def indicators(im):
    from detalhes import detail_estimate
    y=im.convert("L")
    grain,color=detail_estimate(im)
    edge=ImageStat.Stat(ImageChops.difference(y,y.filter(ImageFilter.GaussianBlur(1.2)))).mean[0]
    return dict(contrast_std=round(ImageStat.Stat(y).stddev[0],3),
                fine_residual_mean=round(edge,3),roughness_p75=grain,color_residual_p75=color)


def quality_report(before,after,change):
    a,b=indicators(before),indicators(after)
    flags=[]
    if change['status']!='review_required' or change['mean_max_delta']<1.5:
        flags.append("small_or_local_check_target")
    if b['contrast_std']<a['contrast_std']*.86:
        flags.append("check_flattened_tones")
    if b['fine_residual_mean']>a['fine_residual_mean']*1.45+.25:
        flags.append("check_noise_or_halos")
    if b['fine_residual_mean']<a['fine_residual_mean']*.65:
        flags.append("check_lost_texture")
    if b['roughness_p75']>a['roughness_p75']+1:
        flags.append("check_shadow_noise")
    return dict(before=a,after=b,flags=flags,visual_approval=False,
                scope="native before resizing; residuals include both detail and noise")
