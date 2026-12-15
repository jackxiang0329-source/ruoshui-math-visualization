"""Shared deterministic EP001 geometry for render backends."""
import numpy as np
from engine.geometry import hypercube, rotation, project


def sample_ep001(phase):
    v, edges = hypercube(4)
    theta = 2*np.pi*phase
    q = v @ rotation(4, 0, 3, theta).T @ rotation(4, 1, 2, theta).T
    return project(q, 4.), edges


def verify_scene():
    a, edges = sample_ep001(0)
    b, _ = sample_ep001(1)
    np.testing.assert_allclose(a,b,atol=1e-12)
    for phase in np.linspace(0,1,361):
        p,e = sample_ep001(phase)
        assert p.shape == (16,3) and e == edges and np.isfinite(p).all()
        assert all(np.linalg.norm(p[i]-p[j]) > 1e-8 for i,j,_ in e)
    print('PASS: 361 scenes, stable topology, finite points, noncollapsed edges, loop')


if __name__ == '__main__':
    verify_scene()
