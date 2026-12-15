"""Blender 4.x candidate scene. Run with blender -b -t 2 -P engine/blender_scene.py -- ... ."""
import argparse
import hashlib
import json
import time
import sys
from pathlib import Path
from math import sin, cos, pi
from itertools import product
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.scene_data import sample_ep001, verify_scene
from engine.geometry import hypercube
from engine.timeline import DURATION, shot_at, phase_at, visible_vertices, selftest
from engine.construction import construction, verify as verify_construction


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


def fit_camera(scene, cam, pts, cinematic=False):
    # Conservative projected bounds of all vertex spheres and connecting tubes.
    corners=[Vector(p)+Vector(d) for p in pts for d in product((-.08,.08), repeat=3)]
    if cinematic:
        # Center the projected bounding box rather than the arithmetic vertex mean.
        basis=cam.rotation_euler.to_matrix()
        right,up=basis.col[0],basis.col[1]
        xx=[(p-cam.location).dot(right) for p in corners]
        yy=[(p-cam.location).dot(up) for p in corners]
        cam.location+=right*((min(xx)+max(xx))/2)+up*((min(yy)+max(yy))/2)
        cam.data.ortho_scale=.72
    else:
        cam.data.ortho_scale=4.0
    for _ in range(80):
        bpy.context.view_layer.update()
        uv=[world_to_camera_view(scene,cam,p) for p in corners]
        if all(.09<=p.x<=.79 and .33<=p.y<=.70 and p.z>0 for p in uv):
            return
        cam.data.ortho_scale*=1.08
    raise RuntimeError("camera could not fit projected geometry into safe region")


def import_node(scene, glb, mat):
    """Import the actual Sculta unit-diameter GLB once; reuse its mesh in all nodes."""
    before=set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb.resolve()))
    imported=[o for o in scene.objects if o not in before]
    meshes=[o for o in imported if o.type=='MESH']
    if len(meshes)!=1:
        raise RuntimeError("expected exactly one Sculta mesh")
    obj=meshes[0]
    pts=[obj.matrix_world @ Vector(v) for v in obj.bound_box]
    low=[min(p[i] for p in pts) for i in range(3)]
    high=[max(p[i] for p in pts) for i in range(3)]
    if any(abs(b-a-1)>.03 or abs((a+b)/2)>.03 for a,b in zip(low,high)):
        raise RuntimeError("unexpected Sculta asset scale or center")
    data=obj.data.copy()
    data.transform(obj.matrix_world)
    data.transform(Matrix.Scale(.132,4))
    data.materials.clear()
    data.materials.append(mat)
    for poly in data.polygons: poly.use_smooth=True
    for item in imported: bpy.data.objects.remove(item,do_unlink=True)
    return data, {'sha256':hashlib.sha256(glb.read_bytes()).hexdigest(),
                  'vertices':len(data.vertices),'polygons':len(data.polygons),
                  'original_extent':[b-a for a,b in zip(low,high)],
                  'scene_diameter':.132}


def make_scene(width,height,fps,seconds,glb=None,storyboard=False,frames=None,samples=32,growth=False,cinematic=False):
    verify_scene()
    if storyboard: selftest()
    if growth: verify_construction()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    # Ubuntu Blender 4.0.2 is built without OpenImageDenoiser.
    # Compatibility smoke only; production render needs supported denoising or higher samples.
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='AgX'
    scene.render.film_transparent=storyboard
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
        data.bevel_depth=(.052 if axis==3 else .042) if cinematic else (.042 if axis==3 else .032)
        data.bevel_resolution=4
        data.use_fill_caps=True
        spline=data.splines.new('POLY')
        spline.points.add(1)
        obj=bpy.data.objects.new(data.name,data)
        scene.collection.objects.link(obj)
        data.materials.append(mats[2 if axis==3 else i%2])
        rods.append((obj,spline,i,j))
    nodes=[]
    shared,asset=import_node(scene,glb,mats[3]) if glb else (None,None)
    for i in range(16):
        if shared is not None:
            obj=bpy.data.objects.new(f'vertex_{i}',shared)
            scene.collection.objects.link(obj)
        else:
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
    vertices,_=hypercube()
    frames=list(range(1,scene.frame_end+1)) if frames is None else frames
    checks=[]
    for frame in frames:
        t=(frame-1)/fps
        phase=phase_at(t) if storyboard else (frame-1)/scene.frame_end
        if growth:
            pts,visible,progress=construction(t)
        else:
            visible=visible_vertices(vertices,shot_at(t)[2]) if storyboard else set(range(16))
            pts,_=sample_ep001(phase)
            progress=1.
        for obj,spline,i,j in rods:
            obj.hide_render=not (i in visible and j in visible)
            obj.keyframe_insert(data_path='hide_render',frame=frame)
            for point,position in zip(spline.points,(pts[i],pts[j])):
                point.co=(*position,1)
                point.keyframe_insert(data_path='co',frame=frame)
        for i,(obj,position) in enumerate(zip(nodes,pts)):
            obj.hide_render=i not in visible
            obj.keyframe_insert(data_path="hide_render",frame=frame)
            obj.location=position
            obj.keyframe_insert(data_path='location',frame=frame)
        angle=.6+.4*sin(2*pi*phase)
        center=Vector(pts[sorted(visible)].mean(axis=0))
        cam.location=center+Vector((10*cos(angle),10*sin(angle),5.2))
        look_at(cam,center)
        fit_camera(scene,cam,pts[sorted(visible)],cinematic)
        cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
        cam.keyframe_insert(data_path='location',frame=frame)
        cam.keyframe_insert(data_path='rotation_euler',frame=frame)
        checks.append({'frame':frame,'time':t,'growth_progress':progress,'visible_nodes':len(visible),'visible_edges':sum(i in visible and j in visible for _,_,i,j in rods)})
    # Evaluate keyed transforms at the actual selected render frames.
    for record in checks:
        frame=record['frame']; scene.frame_set(frame); bpy.context.view_layer.update()
        t=record['time']; phase=phase_at(t) if storyboard else (frame-1)/scene.frame_end
        if growth:
            pts,visible,progress=construction(t)
            assert abs(progress-record['growth_progress'])<1e-12
        else:
            pts,_=sample_ep001(phase)
            visible=visible_vertices(vertices,shot_at(t)[2]) if storyboard else set(range(16))
        assert all((obj.location-Vector(p)).length<1e-5 for obj,p in zip(nodes,pts))
        assert all((Vector(point.co[:3])-Vector(pts[index])).length<1e-5
                   for _,spline,i,j in rods for point,index in zip(spline.points,(i,j)))
        assert sum(not obj.hide_render for obj in nodes)==record['visible_nodes']
        assert sum(not obj.hide_render for obj,_,_,_ in rods)==record['visible_edges']
        corners=[Vector(pts[i])+Vector(d) for i in visible for d in product((-.08,.08),repeat=3)]
        assert all(.089<=p.x<=.791 and .329<=p.y<=.701 and p.z>0 for p in [world_to_camera_view(scene,cam,q) for q in corners])
    scene.frame_set(frames[0])
    return scene, {'asset':asset,'keyed_frames':len(frames),'checks':checks,'storyboard':storyboard,'samples':samples,'growth':growth,'cinematic_camera':cinematic}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'renders/EP001_blender')
    parser.add_argument('--mode',choices=['still','clip','sample'],default='still')
    parser.add_argument('--master',action='store_true',help='Native 4K60 geometry pass, not final composite')
    parser.add_argument('--glb',type=Path)
    parser.add_argument('--storyboard',action='store_true')
    parser.add_argument('--width',type=int,choices=[540,720,1080,2160])
    parser.add_argument('--fps',type=int,choices=[30,60])
    parser.add_argument('--frames',help='Comma-separated frame indices; sample mode only')
    parser.add_argument('--samples',type=int,default=32)
    parser.add_argument('--growth',action='store_true')
    parser.add_argument('--cinematic-camera',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    width,height,fps=(2160,3840,60) if args.master else (540,960,30)
    width=args.width or width; height=width*16//9; fps=args.fps or fps
    seconds=DURATION if args.storyboard else 4
    if args.growth and not args.storyboard: parser.error('growth requires storyboard')
    if args.storyboard and not args.glb: parser.error("storyboard requires a real Sculta GLB")
    if (args.mode=='sample') != bool(args.frames): parser.error("sample mode requires --frames and vice versa")
    frames=sorted(set(map(int,args.frames.split(',')))) if args.frames else None
    if frames and not all(1<=f<=seconds*fps for f in frames): parser.error("frame outside timeline")
    if args.samples<1: parser.error("samples must be positive")
    scene,report=make_scene(width,height,fps,seconds,args.glb,args.storyboard,frames,args.samples,args.growth,args.cinematic_camera)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    (out/'render-report.json').unlink(missing_ok=True)
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=str(out/'frame_')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
    if args.mode=='still':
        scene.render.filepath=str(out/'still.png')
        bpy.ops.render.render(write_still=True)
    elif args.mode=='sample':
        report['renders']=[]
        for frame in frames:
            scene.frame_set(frame)
            target=out/f'frame_{frame:05}.png'
            scene.render.filepath=str(target)
            start=time.monotonic(); bpy.ops.render.render(write_still=True)
            report['renders'].append({'frame':frame,'seconds':time.monotonic()-start,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    else:
        bpy.ops.render.render(animation=True)
    report.update(width=width,height=height,fps=fps,duration=seconds,mode=args.mode)
    (out/'render-report.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
