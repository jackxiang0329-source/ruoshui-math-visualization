"""Hopf fibers in S^3, stereographic projection and numerical link audit."""
import numpy as np

# Avoid the south base pole, whose fiber contains the projection pole.
BASES=np.array([(theta,phi) for theta in (.45,.95,1.45) for phi in (0,2*np.pi/3,4*np.pi/3)])


def fiber(theta,phi,n=256):
    t=np.arange(n)*2*np.pi/n
    z1=np.cos(theta/2)*np.exp(1j*(t+phi)); z2=np.sin(theta/2)*np.exp(1j*t)
    return np.column_stack((z1,z2))


def hopf(z):
    a,b=np.moveaxis(z,-1,0); c=2*a*b.conj()
    return np.stack((c.real,c.imag,np.abs(a)**2-np.abs(b)**2),axis=-1)


def project(z):
    a,b=np.moveaxis(z,-1,0); den=1-b.imag
    if np.any(den<=1e-8): raise ValueError('projection pole: do not close a clipped fiber')
    return np.stack((a.real,a.imag,b.real),axis=-1)/den[...,None]


def link(a,b):
    # Midpoint quadrature of Gauss integral on closed polygonal curves.
    da=np.roll(a,-1,axis=0)-a; db=np.roll(b,-1,axis=0)-b
    r=(a+da/2)[:,None,:]-(b+db/2)[None,:,:]
    d=np.linalg.norm(r,axis=-1)
    if d.min()<1e-8: raise ValueError('near intersection')
    val=np.sum(np.sum(r*np.cross(da[:,None,:],db[None,:,:]),axis=-1)/d**3)/(4*np.pi)
    return float(val)


def verify():
    z=np.array([fiber(*p) for p in BASES]); c=project(z)
    expected=np.stack((np.sin(BASES[:,0])*np.cos(BASES[:,1]),np.sin(BASES[:,0])*np.sin(BASES[:,1]),np.cos(BASES[:,0])),axis=-1)
    norm_err=float(np.max(np.abs(np.sum(np.abs(z)**2,axis=-1)-1)))
    map_err=float(np.max(np.abs(hopf(z)-expected[:,None,:])))
    assert norm_err<1e-12 and map_err<1e-12
    np.testing.assert_allclose(np.linalg.norm(hopf(z),axis=-1),1,atol=1e-12)
    # Each projected fiber is a Euclidean circle: fit plane and check radius.
    circle_err=[]; links=[]; separations=[]; fine=[]
    for curve in c:
        q=curve-curve.mean(axis=0); _,_,v=np.linalg.svd(q,full_matrices=False)
        assert np.max(np.abs(q@v[-1]))<1e-12
        xy=q@v[:2].T; center=np.linalg.lstsq(np.column_stack((2*xy,np.ones(len(xy)))),np.sum(xy*xy,axis=1),rcond=None)[0][:2]
        radii=np.linalg.norm(xy-center,axis=1); circle_err.append(float(np.ptp(radii)))
    assert max(circle_err)<1e-12
    for i in range(len(c)):
        for j in range(i):
            separations.append(float(np.min(np.linalg.norm(c[i,:,None]-c[j,None,:],axis=-1))))
            links.append(link(c[i,::2],c[j,::2])); fine.append(link(c[i],c[j]))
    assert min(separations)>.01
    assert np.max(np.abs(np.abs(fine)-1))<.005 and np.max(np.abs(np.abs(fine)-1))<np.max(np.abs(np.abs(links)-1))
    # Unlinked control: separated parallel circles.
    t=np.arange(256)*2*np.pi/256; control=np.column_stack((np.cos(t),np.sin(t),0*t))
    assert abs(link(control,control+[0,0,3]))<1e-10
    report={'fibers':len(c),'samples_per_fiber':256,'norm_error':norm_err,'map_error':map_err,'circle_radius_spread':max(circle_err),'pole_den_min':float(np.min(1-z[...,1].imag)),'sample_separation_min':min(separations),'pairs':len(fine),'link_coarse_error':float(np.max(np.abs(np.abs(links)-1))),'link_fine_error':float(np.max(np.abs(np.abs(fine)-1))),'links':fine,'unlinked_control':link(control,control+[0,0,3])}
    print(report,flush=True); return c,expected,report

if __name__=='__main__': verify()
