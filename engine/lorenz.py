"""Lorenz ODE, fixed-step RK4 and independent short-horizon reference checks."""
import numpy as np
from scipy.integrate import solve_ivp

PARAMS=(10.,28.,8/3)
INITIAL=np.array([[1.,1.,1.],[1.00001,1.,1.]])
DT=.005
T=35.


def rhs(q):
    x,y,z=np.moveaxis(np.asarray(q),-1,0)
    s,r,b=PARAMS
    return np.stack((s*(y-x),x*(r-z)-y,x*y-b*z),axis=-1)


def integrate(initial=INITIAL, dt=DT, end=T):
    n=round(end/dt)
    if dt<=0 or abs(n*dt-end)>1e-10: raise ValueError('invalid time grid')
    q=np.asarray(initial,dtype=float).copy(); path=np.empty((n+1,*q.shape)); path[0]=q
    for i in range(n):
        a=rhs(q); b=rhs(q+dt*a/2); c=rhs(q+dt*b/2); d=rhs(q+dt*c)
        q=q+dt*(a+2*b+2*c+d)/6; path[i+1]=q
    if not np.isfinite(path).all(): raise ValueError('nonfinite trajectory')
    return path


def verify():
    s,r,b=PARAMS; a=np.sqrt(b*(r-1))
    np.testing.assert_allclose(rhs([[0,0,0],[a,a,r-1],[-a,-a,r-1]]),0,atol=1e-12)
    q=INITIAL[0]; sym=np.array([-1,-1,1]); np.testing.assert_allclose(rhs(q*sym),rhs(q)*sym)
    # Short-horizon convergence only: chaotic trajectories cannot be certified by long-time pointwise comparison.
    end=8.; ref=solve_ivp(lambda t,y:rhs(y),[0,end],q,method='DOP853',rtol=2e-13,atol=2e-14,dense_output=True)
    assert ref.success
    errors=[]
    for dt in (.02,.01,.005,.0025):
        p=integrate(q,dt,end); exact=ref.sol(np.linspace(0,end,len(p))).T
        errors.append(float(np.max(np.linalg.norm(p-exact,axis=1))))
    ratios=[a/b for a,b in zip(errors,errors[1:])]
    assert min(ratios)>12 and errors[2]<.002
    paths=integrate(); distances=np.linalg.norm(paths[:,0]-paths[:,1],axis=1)
    assert abs(distances[0]-1e-5)<1e-12 and np.all(distances>0)
    assert np.max(distances)>1
    # State separation is a finite-time illustration, not a Lyapunov exponent estimate.
    report={'rk4_dt':DT,'reference_horizon':end,'steps':[.02,.01,.005,.0025],'max_errors':errors,'ratios':ratios,'initial_distance':float(distances[0]),'max_distance':float(distances.max()),'first_distance_gt_1':float(np.flatnonzero(distances>1)[0]*DT),'samples':len(paths),'divergence':-sum((PARAMS[0],1,PARAMS[2]))}
    print(report,flush=True); return paths,distances,report

def export_trajectory(path):
    """Export the verified mathematical grid for renderers without SciPy."""
    from pathlib import Path
    path=Path(path)
    if path.suffix!='.npz': raise ValueError('trajectory export requires .npz')
    paths,dist,_=verify()
    path.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(path,t=np.arange(len(paths))*DT,paths=paths,distance=dist)
    return path


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',help='write verified trajectory NPZ')
    a=p.parse_args()
    if a.out: export_trajectory(a.out)
    else: verify()
