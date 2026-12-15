"""Blender 4.x candidate scene. Run with blender -b -t 2 -P engine/blender_scene.py -- ... ."""
import argparse
import sys
from pathlib import Path
from math import sin, cos, pi
from itertools import product
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.scene_data import sample_ep001, verify_scene


def material(name,color,metallic):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Metallic'].default_value=metallic
    shader.inputs['Roughness'].default_value=.27
    return mat


def look_at(obj, target=(0,0,0)):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def fit_camera(scene, cam, pts):
    # Conservative projected bounds of all vertex spheres and connecting tubes.
    corners=[Vector(p)+Vector(d) for p in pts for d in product((-.08,.08), repeat=3)]
    cam.data.ortho_scale=4.0
    for _ in range(48):
        bpy.context.view_layer.update()
        uv=[world_to_camera_view(scene,cam,p) for p in corners]
        if all(.09<=p.x<=.79 and .33<=p.y<=.70 and p.z>0 for p in uv):
            return
        cam.data.ortho_scale*=1.08
    raise RuntimeError("camera could not fit projected geometry into safe region")


def make_scene(width,height,fps,seconds):
    verify_scene()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=32
    # Ubuntu Blender 4.0.2 is built without OpenImageDenoiser.
    # Compatibility smoke only; production render needs supported denoising or higher samples.
    scene.cycles.use_denoising=False
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.fps=fps
    scene.frame_start=1
    scene.frame_end=round(fps*seconds)
    scene.world=bpy.data.worlds.new('Night')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.05,.10,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    mats=[material('cyan',(.04,.48,.9),.65),material('violet',(.46,.14,.86),.65),
          material('fourth_dimension',(.94,.42,.08),.7),material('node',(.65,.8,.95),.45)]
    pts,edges=sample_ep001(0)
    rods=[]
    for i,j,axis in edges:
        data=bpy.data.curves.new(f'edge_{i}_{j}','CURVE')
        data.dimensions='3D'
        data.bevel_depth=.042 if axis==3 else .032
        data.bevel_resolution=4
        data.use_fill_caps=True
        spline=data.splines.new('POLY')
        spline.points.add(1)
        obj=bpy.data.objects.new(data.name,data)
        scene.collection.objects.link(obj)
        data.materials.append(mats[2 if axis==3 else i%2])
        rods.append((spline,i,j))
    nodes=[]
    for i in range(16):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.066)
        obj=bpy.context.object
        obj.name=f'vertex_{i}'
        obj.data.materials.append(mats[3])
        for poly in obj.data.polygons: poly.use_smooth=True
        nodes.append(obj)
    for pos,color,power,size in [((4,-5,7),(.75,.87,1),1250,5),
                                  ((-5,3,2),(.55,.35,1),1000,4),
                                  ((2,4,-3),(1,.61,.26),1100,3)]:
        data=bpy.data.lights.new('area','AREA')
        data.energy=power
        data.color=color
        data.shape='DISK'
        data.size=size
        obj=bpy.data.objects.new('area',data)
        scene.collection.objects.link(obj)
        obj.location=pos
        look_at(obj)
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.shift_x=.06
    cam.data.shift_y=0
    # Every rendered frame is keyed from the same exact mathematical sampler.
    for frame in range(1,scene.frame_end+1):
        phase=(frame-1)/scene.frame_end
        pts,_=sample_ep001(phase)
        for spline,i,j in rods:
            for point,position in zip(spline.points,(pts[i],pts[j])):
                point.co=(*position,1)
                point.keyframe_insert(data_path='co',frame=frame)
        for obj,position in zip(nodes,pts):
            obj.location=position
            obj.keyframe_insert(data_path='location',frame=frame)
        angle=.6+.4*sin(2*pi*phase)
        cam.location=(10*cos(angle),10*sin(angle),5.2)
        look_at(cam)
        fit_camera(scene,cam,pts)
        cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
        cam.keyframe_insert(data_path='location',frame=frame)
        cam.keyframe_insert(data_path='rotation_euler',frame=frame)
    scene.frame_set(1)
    return scene


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'renders/EP001_blender')
    parser.add_argument('--mode',choices=['still','clip'],default='still')
    parser.add_argument('--master',action='store_true',help='Native 4K60 geometry pass, not final composite')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    width,height,fps=(2160,3840,60) if args.master else (540,960,30)
    # This is a 4-second geometry lighting test, not the full 45-second storyboard.
    scene=make_scene(width,height,fps,4)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(out/'frame_')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
    if args.mode=='still':
        scene.render.filepath=str(out/'still.png')
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


if __name__=='__main__':
    main()
