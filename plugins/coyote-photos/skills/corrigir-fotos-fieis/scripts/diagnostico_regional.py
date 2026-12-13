from metricas import measure,grid_evidence


def diagnose_regions(image,groups):
    """Only supplied boxes are classified. Never infer coverage from their count."""
    items=[]
    for kind,boxes in groups.items():
        for i,box in enumerate(boxes):
            stats=measure(image.crop(box))
            targets=[]
            if stats["mean"]<100 and stats["shadows"]>.2:
                targets.append("shadow")
            if stats["highlights"]>.05:
                targets.append("highlight")
            if stats["flat_residual"]>=3:
                targets.append("noise")
            if stats["sobel"]>1 and stats["contrast"]>8:
                targets.append("edge")
            items.append(dict(kind=kind,index=i+1,box=box,source=stats,targets=targets))
    return items


def diagnose(image,groups):
    items=diagnose_regions(image,groups)
    preview=image.copy()
    preview.thumbnail((1024,1024))
    return dict(regions=items,grid8=grid_evidence(image),overview=measure(preview),
                overview_size=list(preview.size),detection="supplied rectangles only")
