import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import Patch, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.colors import to_rgba
orig=Figure.savefig
def bw(fig):
    skip={id(fig.patch)}|{id(a.patch) for a in fig.axes}
    for o in fig.findobj():
        if id(o) in skip: continue
        if isinstance(o,FancyArrowPatch):
            o.set_color('black')
        elif isinstance(o,Patch):
            fc=to_rgba(o.get_facecolor())
            if fc[3]>0: o.set_facecolor('white')
            ec=to_rgba(o.get_edgecolor())
            if ec[3]>0: o.set_edgecolor('black')
        elif isinstance(o,Line2D): o.set_color('black')
        elif isinstance(o,Text): o.set_color('black')
def save(self,fname,*a,**k):
    fname=str(fname).replace('/f5/','/f5bw/')
    bw(self); return orig(self,fname,*a,**k)
Figure.savefig=save
script=sys.argv[1]; sys.argv=[script]+sys.argv[2:]
exec(compile(open(script).read(),script,'exec'),{'__name__':'__main__'})
