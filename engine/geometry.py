"""Deterministic four-dimensional geometry; no rendering dependencies."""
import itertools
import numpy as np


def hypercube(n=4):
    vertices = np.array(list(itertools.product([-1., 1.], repeat=n)))
    edges = [(i, j, int(np.flatnonzero(a != b)[0]))
             for i, a in enumerate(vertices) for j, b in enumerate(vertices)
             if i < j and np.count_nonzero(a != b) == 1]
    return vertices, edges


def rotation(n, a, b, theta):
    if not 0 <= a < b < n:
        raise ValueError('invalid rotation plane')
    r = np.eye(n)
    c, s = np.cos(theta), np.sin(theta)
    r[a, a] = r[b, b] = c
    r[a, b], r[b, a] = -s, s
    return r


def project(points, distance):
    denominator = distance - points[:, -1:]
    if not np.isfinite(points).all() or not np.isfinite(distance) or np.any(denominator <= 1e-9):
        raise ValueError('projection at or behind camera')
    return distance * points[:, :-1] / denominator


def selftest():
    v, e = hypercube()
    assert v.shape == (16, 4) and len(e) == 32
    assert len(set((i, j) for i, j, _ in e)) == 32
    assert np.all(np.bincount([k for i, j, _ in e for k in (i, j)]) == 4)
    for a, b in itertools.combinations(range(4), 2):
        for t in np.linspace(0, 2*np.pi, 25):
            r = rotation(4, a, b, t)
            np.testing.assert_allclose(r.T @ r, np.eye(4), atol=1e-12)
            np.testing.assert_allclose(np.linalg.det(r), 1, atol=1e-12)
            p = v @ r.T
            np.testing.assert_allclose(np.linalg.norm(p, axis=1), 2, atol=1e-12)
            np.testing.assert_allclose([np.linalg.norm(p[i]-p[j]) for i,j,_ in e], 2, atol=1e-12)
            assert np.isfinite(project(p, 4)).all()
    try:
        project(np.array([[0., 0., 0., 4.]]), 4)
    except ValueError:
        pass
    else:
        raise AssertionError('singularity not rejected')
    print('PASS: topology, 150 rotations, edge lengths, projection, singularity')


if __name__ == '__main__':
    selftest()
