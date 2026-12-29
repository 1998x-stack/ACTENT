"""Executable reference, not application code or validated behavioral model."""
import math
from statistics import median

def position(u, i, w, h):
    if not (0 <= u <= 12 and 1 <= i <= 7 and w > 0 and h > 0):
        raise ValueError('invalid coordinate')
    return (u+.5)*w/13, (7-i+.5)*h/7

def inverse(x,y,w,h):
    if not all(map(math.isfinite,(x,y,w,h))) or min(w,h)<=0:
        raise ValueError('invalid geometry')
    return max(0,min(12,math.floor(13*x/w))), 7-max(0,min(6,math.floor(7*y/h)))

def score(i,u=None,slack=None,long_value=None):
    if not 1<=i<=7 or (u is not None and not 0<=u<=12) or (long_value is not None and not 0<=long_value<=1):
        raise ValueError('invalid score input')
    r=None if slack is None else 1/(1+math.exp(max(-60,min(60,slack/60))))
    terms=[(.45,(i-1)/6),(.30,None if u is None else u/12),(.15,r),(.10,long_value)]
    return sum(w*v for w,v in terms if v is not None)/sum(w for w,v in terms if v is not None)

def allocate(sorted_tasks, available, buffer=.2):
    if available<0 or not 0<=buffer<1: raise ValueError('invalid capacity')
    remaining=math.floor(available*(1-buffer)); selected=[]
    for key,minutes in sorted_tasks:
        if minutes is not None and 0<minutes<=remaining:
            selected.append(key); remaining-=minutes
    return selected,remaining

def calibration(pairs):
    ratios=[a/e for e,a in pairs if e>0 and a>0]
    return max(.5,min(3,median(ratios))) if len(ratios)>=5 else 1.
