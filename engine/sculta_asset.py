"""Validate and use a real Sculta GLB mesh in a VTK scene."""
import hashlib
from pathlib import Path
import numpy as np
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray


def load_node(path, radius=.066):
    path=Path(path)
    mesh=trimesh.load(path,force='scene').to_geometry()
    mesh.merge_vertices()
    if not (mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0):
        raise ValueError('GLB node must be a closed, consistently oriented positive-volume mesh')
    np.testing.assert_allclose(mesh.bounds,[[-.5]*3,[.5]*3],atol=.03)
    if not np.isfinite(mesh.vertices).all():
        raise ValueError('nonfinite vertices')
    vertices=np.asarray(mesh.vertices,dtype=np.float64)*2*radius
    points=vtk.vtkPoints(); points.SetData(numpy_to_vtk(vertices,deep=True))
    offsets=np.arange(0,3*(len(mesh.faces)+1),3,dtype=np.int64)
    cells=vtk.vtkCellArray(); cells.SetData(numpy_to_vtkIdTypeArray(offsets,deep=True),numpy_to_vtkIdTypeArray(np.asarray(mesh.faces,dtype=np.int64).ravel(),deep=True))
    poly=vtk.vtkPolyData(); poly.SetPoints(points); poly.SetPolys(cells)
    normals=vtk.vtkPolyDataNormals(); normals.SetInputData(poly); normals.SplittingOff(); normals.ConsistencyOn(); normals.Update()
    report={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'vertices':len(mesh.vertices),'triangles':len(mesh.faces),'volume_m3':float(mesh.volume),'bounds_m':mesh.bounds.tolist(),'watertight':True,'radius_scene':radius}
    return normals,report
