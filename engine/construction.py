"""Exact coordinate extrusion for EP001's four dimension-building shots."""
import numpy as np
from engine.geometry import hypercube, project
from engine.timeline import shot_at, visible_vertices, phase_at
from engine.scene_data import sample_ep001

GROW_SECONDS=.8
STARTS=(4.5,6.,7.5,9.)


def construction(t):
    """Return projected points, visible indices and extrusion progress.

    In a growth shot, the positive face moves from -1 to +1 in the
    new coordinate; its negative face is fixed. At progress zero use
    only the old face, so no zero-length rendered edge is introduced.
    """
    shot=shot_at(t); v,edges=hypercube(); n=shot[2]
    u=1.
    if shot[0] in STARTS:
        a=min(1.,max(0.,(t-shot[0])/GROW_SECONDS))
        u=a*a*(3-2*a)
        q=v.copy(); axis=n-1
        q[:,axis]=-1+u*(v[:,axis]+1)
        return project(q,4.),visible_vertices(v,n if u>0 else n-1),u
    return sample_ep001(phase_at(t))[0],visible_vertices(v,n),u


def verify():
    v,edges=hypercube(); checked=0
    for start in STARTS:
        n=shot_at(start)[2]; old=visible_vertices(v,n-1); new=visible_vertices(v,n)
        p,vis,u=construction(start); assert vis==old and u==0
        np.testing.assert_allclose(p[list(old)],sample_ep001(0)[0][list(old)],atol=1e-12)
        last=-1.
        for f in range(49):
            t=start+f/60; p,vis,u=construction(t)
            assert np.isfinite(p).all() and last<=u<=1
            assert len(vis)==(2**(n-1) if f==0 else 2**n)
            assert all(np.linalg.norm(p[i]-p[j])>0 for i,j,_ in edges if i in vis and j in vis)
            last=u; checked+=1
        p,vis,u=construction(start+GROW_SECONDS)
        assert vis==new and abs(u-1)<1e-12
        np.testing.assert_allclose(p,sample_ep001(0)[0],atol=1e-12)
    print(f'PASS: {checked} construction samples, four exact start/end faces, monotonic growth, finite projection, noncollapsed visible edges')

if __name__=='__main__': verify()
