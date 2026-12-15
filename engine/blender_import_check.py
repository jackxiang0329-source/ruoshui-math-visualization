"""Blender CLI: import the Sculta metre-scale sphere and verify actual mesh bounds."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes:
    raise RuntimeError('No mesh imported')
points=[o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
extent=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
center=[(max(p[i] for p in points)+min(p[i] for p in points))/2 for i in range(3)]
if any(abs(v-1)>0.03 for v in extent) or any(abs(v)>0.03 for v in center):
    raise RuntimeError(f'Unexpected metre-scale sphere: extent={extent}, center={center}')
print(f'PASS: {len(meshes)} meshes, extent={extent}, center={center}')
