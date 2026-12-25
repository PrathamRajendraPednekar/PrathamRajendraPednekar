from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
class Face:
    def __init__(s,f,**ax):
        s.f=instantiateVariableFont(TTFont(f),ax);s.g=s.f.getGlyphSet();s.c=s.f.getBestCmap();s.u=s.f['head'].unitsPerEm
    def w(s,t,z,tr=0):return sum(s.g[s.c[ord(c)]].width+tr*s.u for c in t)*z/s.u
    def d(s,t,x,y,z,tr=0):
        p=SVGPathPen(s.g,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'));k=z/s.u
        for c in t:
            n=s.c[ord(c)];s.g[n].draw(TransformPen(p,(k,0,0,-k,x,y)));x+=(s.g[n].width+tr*s.u)*k
        return p.getCommands()
    def t(s,t,x,y,z,cls='i',tr=0,a='s'):
        if a=='e':x-=s.w(t,z,tr)
        return f'<path class="{cls}" d="{s.d(t,x,y,z,tr)}"/>'
