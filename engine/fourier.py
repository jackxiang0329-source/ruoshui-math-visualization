"""Original closed otter outline and discrete complex Fourier reconstruction."""
import numpy as np
from scipy.interpolate import CubicSpline

N=1024
# Original hand-authored outline, counterclockwise or clockwise per listed order.
# Coordinates trace head, muzzle, forepaw, belly, hind paw and curled tail.
CONTROL=np.array([[-.72,1.36],[-.98,1.52],[-1.18,1.42],[-1.20,1.14],[-1.04,.95],[-1.10,.64],[-1.12,.30],[-1.29,-.05],[-1.63,-.23],[-1.95,-.20],[-2.08,-.40],[-1.93,-.68],[-1.55,-.85],[-1.08,-.79],[-.76,-.64],[-.53,-.96],[-.19,-1.13],[.18,-1.09],[.44,-.87],[.59,-.52],[.72,-.17],[.97,.04],[1.03,.24],[.84,.35],[.65,.27],[.57,.54],[.89,.69],[1.18,.89],[1.18,1.08],[.92,1.22],[.76,1.39],[.62,1.59],[.37,1.64],[.21,1.44],[-.19,1.49],[-.48,1.43]])


def outline(n=N):
    closed=np.vstack([CONTROL,CONTROL[0]])
    spline=CubicSpline(np.arange(len(closed)),closed,bc_type='periodic')
    dense=spline(np.linspace(0,len(CONTROL),32769))
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(dense,axis=0),axis=1))]
    t=np.arange(n)*arc[-1]/n
    xy=np.column_stack([np.interp(t,arc,dense[:,i]) for i in range(2)])
    return xy[:,0]+1j*xy[:,1]


def coefficients(z):
    c=np.fft.fft(z)/len(z); k=np.rint(np.fft.fftfreq(len(z))*len(z)).astype(int)
    order=np.argsort(-np.abs(c[1:]),kind='stable')+1
    return c[0],k[order],c[order]


def reconstruct(t,center,k,c,m):
    return center+np.exp(2j*np.pi*np.asarray(t)[...,None]*k[:m])@c[:m]


def verify():
    z=outline(); center,k,c=coefficients(z); t=np.arange(N)/N
    raw=np.fft.fft(z)/N; freq=np.rint(np.fft.fftfreq(N)*N).astype(int)
    direct=np.array([np.mean(z*np.exp(-2j*np.pi*j*t)) for j in freq[:32]])
    np.testing.assert_allclose(raw[:32],direct,atol=1e-12)
    np.testing.assert_allclose(np.fft.ifft(raw*N),z,atol=1e-12)
    np.testing.assert_allclose(np.mean(np.abs(z)**2),np.sum(np.abs(raw)**2),atol=1e-12)
    errors=[]
    for m in (1,5,20,64):
        q=reconstruct(t,center,k,c,m); e=float(np.sqrt(np.mean(np.abs(q-z)**2)))
        np.testing.assert_allclose(e,np.sqrt(np.sum(np.abs(c[m:])**2)),atol=1e-12)
        np.testing.assert_allclose(reconstruct(0,center,k,c,m),reconstruct(1,center,k,c,m),atol=1e-12)
        errors.append(e)
    assert all(a>b for a,b in zip(errors,errors[1:])) and errors[-1]<.02
    test=np.exp(2j*np.pi*3*t); a,b,d=coefficients(test)
    assert b[0]==3 and abs(d[0]-1)<1e-12 and abs(a)<1e-12
    report={'samples':N,'control_points':len(CONTROL),'terms':[1,5,20,64],'rms_errors':errors,'center':[center.real,center.imag],'direct_dft_max_error':float(np.max(np.abs(raw[:32]-direct))),'inverse_max_error':float(np.max(np.abs(np.fft.ifft(raw*N)-z))),'parseval_error':float(abs(np.mean(np.abs(z)**2)-np.sum(np.abs(raw)**2))),'frequencies':k[:64].tolist()}
    print(report,flush=True); return z,center,k,c,report

if __name__=='__main__': verify()
