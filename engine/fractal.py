"""Deterministic finite escape-time sampling, independent of the renderer."""
import numpy as np


def escape(c, limit=256):
    if not isinstance(limit, int) or not 1<=limit<=10000:
        raise ValueError('invalid iteration limit')
    c=np.asarray(c,dtype=np.complex128)
    if not np.isfinite(c).all(): raise ValueError('nonfinite parameter')
    z=np.zeros_like(c); count=np.zeros(c.shape,dtype=np.int32)
    smooth=np.full(c.shape,float(limit)); active=np.ones(c.shape,dtype=bool)
    for n in range(1,limit+1):
        z[active]=z[active]**2+c[active]
        escaped=active & (np.abs(z)>2)
        count[escaped]=n
        smooth[escaped]=n+1-np.log2(np.log(np.abs(z[escaped])))
        active[escaped]=False
        if not active.any(): break
    return count,smooth


def field(center, span, resolution=225, limit=256):
    if not np.isfinite(span) or span<=0 or resolution<2: raise ValueError('invalid grid')
    axis=np.linspace(-span/2,span/2,resolution)
    c=center+axis[None,:]+1j*axis[:,None]
    count,smooth=escape(c,limit)
    # Display height is a capped logarithmic encoding, not a third dimension of M.
    height=np.clip(np.log1p(np.maximum(smooth,0))/np.log1p(limit),0,1)
    return count,height


def selftest():
    c=np.array([0,-1,-2,0.25,1,2,3,-3,1j],dtype=complex)
    got,_=escape(c,256)
    np.testing.assert_array_equal(got,[0,0,0,0,3,2,1,1,0])
    rng=np.random.default_rng(1101)
    samples=rng.uniform(-2,1,500)+1j*rng.uniform(-1.5,1.5,500)
    counts,values=escape(samples,128)
    def scalar(c):
        z=0j
        for n in range(1,129):
            z=z*z+c
            if abs(z)>2: return n
        return 0
    np.testing.assert_array_equal(counts,[scalar(c) for c in samples])
    np.testing.assert_array_equal(counts,escape(samples.conj(),128)[0])
    more,_=escape(samples,256)
    np.testing.assert_array_equal(more[counts>0],counts[counts>0])
    assert np.isfinite(values).all()
    for center,span in [(-.55+0j,3.25),(-.743643887+.131825904j,.06),(-.743643887+.131825904j,.008)]:
        a,h=field(center,span,65); assert a.shape==(65,65) and np.isfinite(h).all() and h.min()>=0 and h.max()<=1
    print('PASS: 9 known orbits, 500 independent scalar comparisons, conjugation, iteration monotonicity, 3 finite grids')

if __name__=='__main__': selftest()
