"""Plan a separate derivative. No neural weights in this module."""
def recommend(size,requested=None,cm=None,ppi=300):
    if min(size)<1 or not 72<=ppi<=1200:
        raise ValueError("Invalid size or print density")
    if cm is not None:
        if requested is not None or not 0<cm<=500:
            raise ValueError("Choose one target")
        requested=round(cm/2.54*ppi)
    long=max(size)
    target=requested if requested is not None else (long*2 if long<1600 else long)
    if target<=long:
        return dict(action="native",size=list(size))
    new=[max(1,round(n*target/long)) for n in size]
    if target>8192 or new[0]*new[1]>52_000_000:
        return dict(action="unsupported",size=new)
    return dict(action="review_before_enlarging",size=new,edge=target,
                detail="limited" if long<900 or target>long*2 else "inspect",
                method="conventional only; inspect the native master first")
