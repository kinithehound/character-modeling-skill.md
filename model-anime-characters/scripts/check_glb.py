"""Run in a disposable, factory-startup Blender process. See SKILL.md."""
import argparse
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
import bpy
import bmesh
from mathutils import Vector

def measure(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    row = dict(name=obj.name, triangles=len(mesh.loop_triangles),
               zero_area=sum(t.area <= 0 for t in mesh.loop_triangles),
               boundary_edges=sum(e.is_boundary for e in bm.edges),
               multi_face_edges=sum(len(e.link_faces)>2 for e in bm.edges),
               winding_conflicts=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
               uv_layers=len(mesh.uv_layers), materials=[m.name if m else None for m in mesh.materials],
               morphs=[k.name for k in mesh.shape_keys.key_blocks] if mesh.shape_keys else [],
               armature=obj.find_armature().name if obj.find_armature() else None)
    bm.free()
    return row

def views(folder, center, size, pixels, samples):
    scene = bpy.context.scene
    review.start()
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.render.resolution_x = scene.render.resolution_y = pixels
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = True
    scene.world = bpy.data.worlds.new('Inspection')
    scene.world.color = (.55,.55,.55)
    for ob in list(scene.objects):
        if ob.type == 'LIGHT':
            ob.hide_render = True
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = size
    cam.data.clip_start, cam.data.clip_end = size*.01, size*10
    def aim(obj, position):
        obj.location = center + position*size
        obj.rotation_euler = (-position).to_track_quat('-Z','Y').to_euler()
    for pos, power in [((-1,-2,2),85),((2,-1,1),38),((0,2,2),100)]:
        bpy.ops.object.light_add(type='AREA')
        light = bpy.context.object
        aim(light,Vector(pos))
        light.data.energy = power*size*size
        light.data.size = 2*size
    for angle in (0,45,90,180,270,315):
        a = math.radians(angle)
        aim(cam,Vector((math.sin(a),-math.cos(a),0))*3)
        scene.render.filepath = str(folder / f'view_{angle:03}.png')
        review.enforce()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not Path(scene.render.filepath).is_file():
            raise RuntimeError(f'Missing Cycles view at angle {angle}')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('asset',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--pixels',type=int,default=384)
    parser.add_argument("--samples",type=int,default=12)
    parser.add_argument('--budget',type=int)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a new background factory session')
    if args.asset.suffix.lower() != '.glb' or not args.asset.is_file():
        raise ValueError('Expected an existing GLB')
    folder = args.output.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    review.start()
    bpy.ops.import_scene.gltf(filepath=str(args.asset.resolve()))
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes:
        raise ValueError('No mesh objects imported')
    corners = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    if not all(math.isfinite(x) for p in corners for x in p):
        raise ValueError('Invalid bounds')
    lo = Vector(tuple(map(min,zip(*corners))))
    hi = Vector(tuple(map(max,zip(*corners))))
    span = hi-lo
    rows = [measure(o) for o in meshes]
    total = sum(row['triangles'] for row in rows)
    errors = []
    if not total or not span.length:
        errors.append('Empty geometry')
    if args.budget is not None and total > args.budget:
        errors.append(f'{total} triangles exceeds {args.budget}')
    if any(row['zero_area'] for row in rows):
        errors.append('Collapsed triangles')
    data = dict(engine=bpy.context.scene.render.engine, asset=args.asset.name, triangles=total, dimensions_m=list(span),
                meshes=rows, errors=errors)
    (folder/'report.json').write_text(json.dumps(data,indent=2))
    print(f'{len(rows)} meshes, {total} triangles, dimensions {tuple(span)}')
    if args.pixels < 1 or args.samples < 1:
        raise ValueError('Use a positive image size and sample count')
    if span.length:
        size = 1.12*max(math.hypot(span.x,span.y),span.z)
        views(folder,(hi+lo)/2,size,args.pixels,args.samples)
    if errors:
        raise ValueError(errors)

if __name__ == '__main__':
    main()
