"""Shared 45-second EP001 time axis."""
import math
DURATION=45
# start, end, visible dimension, formula index (-1 none), title, subtitle
SHOTS=[(0,3,4,-1,'你能看见第四维吗？','这不是两个独立的立方体'),(3,4.5,0,-1,'从一个点开始','零维 · 1个顶点'),(4.5,6,1,-1,'向一个方向延伸','一维 · 2个顶点'),(6,7.5,2,-1,'再增加一个方向','二维 · 4个顶点'),(7.5,9,3,-1,'第三个方向','三维 · 8个顶点'),(9,12,4,0,'再增加第四个方向','四维超立方体'),(12,16,4,1,'十六个顶点 · 三十二条棱','金色代表第四个坐标方向'),(16,25,4,2,'在第四维旋转','同时旋转两个坐标平面'),(25,32,4,3,'把四维投影到三维','投影中的长度会改变'),(32,42,4,3,'我们看到的是投影','不是直接看见四维空间'),(42,45,4,-1,'数学，比想象更奇妙','三千弱水杂谈 · 数学视觉奇观')]

def shot_at(t):
    if not math.isfinite(t) or not 0<=t<DURATION: raise ValueError('invalid time')
    return next(s for s in SHOTS if s[0]<=t<s[1])

def phase_at(t):
    shot_at(t)
    if t<3: return .1+.18*t/3
    if t<16: return 0.
    if t<42:
        u=(t-16)/26
        return 1.1*u*u*(3-2*u)
    return 1.1

def visible_vertices(vertices,n):
    if not 0<=n<=4: raise ValueError('invalid dimension')
    return {i for i,v in enumerate(vertices) if all(c==-1 for c in v[n:])}

def selftest():
    import numpy as np
    from engine.geometry import hypercube
    from engine.scene_data import sample_ep001
    v,e=hypercube()
    assert SHOTS[0][0]==0 and SHOTS[-1][1]==DURATION and all(a[1]==b[0] for a,b in zip(SHOTS,SHOTS[1:]))
    for n in range(5):
        vis=visible_vertices(v,n)
        assert len(vis)==2**n and sum(i in vis and j in vis for i,j,_ in e)==(0 if n==0 else n*2**(n-1))
    for f in range(45*60):
        p,_=sample_ep001(phase_at(f/60)); assert np.isfinite(p).all()
    np.testing.assert_allclose(sample_ep001(phase_at(0))[0],sample_ep001(phase_at(44.99))[0],atol=1e-12)
    print('PASS: 11 shots, 5 dimension counts, 2700 finite samples, loop')

if __name__=='__main__': selftest()
