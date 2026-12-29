"""Session-local Cycles guard and visual review for Blender working copies."""
import bpy
import json
from pathlib import Path
from mathutils import Vector


def enforce(*_):
    for scene in bpy.data.scenes:
        if scene.render.engine != 'CYCLES':
            scene.render.engine = 'CYCLES'
        if scene.render.engine != 'CYCLES' or not hasattr(scene, 'cycles'):
            raise RuntimeError(f'Cycles unavailable for {scene.name}')


def start():
    """Call after opening a working file and after each factory reset."""
    enforce()
    handlers = bpy.app.handlers
    for queue in (handlers.depsgraph_update_post, handlers.save_pre, handlers.render_pre):
        if enforce not in queue:
            queue.append(enforce)


def screenshot(folder):
    """Capture the actual Blender window after its view has been updated."""
    if bpy.app.background:
        return None
    path = folder / 'blender.png'
    bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=2)
    if 'FINISHED' not in bpy.ops.screen.screenshot(filepath=str(path), check_existing=False):
        raise RuntimeError('Capture the active Blender window manually')
    if not path.is_file():
        raise RuntimeError('Blender screenshot missing')
    return path.name


def capture(folder, frames=None, samples=12, percent=50):
    """Capture the active camera at one or more frames without overwriting a try."""
    start()
    sc = bpy.context.scene
    r = sc.render
    folder = Path(folder).resolve()
    frames = list(dict.fromkeys([sc.frame_current] if frames is None else frames))
    if not frames or not all(isinstance(f, int) for f in frames):
        raise ValueError('Provide integer review frames')
    if not (1 <= percent <= 100 and samples >= 1):
        raise ValueError('Check preview percentage and sample count')
    folder.mkdir(parents=True, exist_ok=False)
    info = dict(engine='CYCLES', mode='background' if bpy.app.background else 'window',
                scene=sc.name, samples=samples, captures=[], status='capturing')
    manifest = folder / 'review.json'
    original = (sc.frame_current, sc.frame_subframe, sc.camera, r.filepath,
                r.resolution_percentage, r.image_settings.file_format,
                r.use_file_extension, sc.cycles.samples, sc.cycles.use_denoising,
                sc.cycles.device, r.use_border, r.use_multiview)
    try:
        try:
            info['screenshot'] = screenshot(folder)
        except (RuntimeError, AttributeError, TypeError) as exc:
            info.update(screenshot=None, window_error=str(exc))
            print('Window capture failed. Take a manual Blender screenshot.', exc)
        if sc.camera is None:
            raise ValueError('Frame the subject with a review camera first')
        sc.cycles.samples = samples
        sc.cycles.use_denoising = False
        r.resolution_percentage = percent
        r.image_settings.file_format = 'PNG'
        r.use_file_extension = True
        r.use_border = r.use_multiview = False
        for frame in frames:
            sc.frame_set(frame)
            enforce()
            path = folder / f'frame_{frame:05d}.png'
            r.filepath = str(path)
            try:
                result = bpy.ops.render.render(write_still=True)
            except RuntimeError:
                if sc.cycles.device != 'GPU':
                    raise
                sc.cycles.device = 'CPU'
                enforce()
                result = bpy.ops.render.render(write_still=True)
            if ('FINISHED' not in result or not path.is_file() or
                    not path.stat().st_size or r.engine != 'CYCLES'):
                raise RuntimeError(f'Incomplete Cycles capture at frame {frame}')
            info['captures'].append(dict(frame=frame, file=path.name, camera=sc.camera.name,
                                         device=sc.cycles.device))
        info['status'] = 'awaiting visual review'
    except Exception as exc:
        info.update(status='failed', error=str(exc))
        raise
    finally:
        manifest.write_text(json.dumps(info, indent=2))
        (frame, sub, camera, r.filepath, r.resolution_percentage,
         r.image_settings.file_format, r.use_file_extension, sc.cycles.samples,
         sc.cycles.use_denoising, sc.cycles.device, r.use_border, r.use_multiview) = original
        sc.frame_set(frame, subframe=sub)
        sc.camera = camera
        enforce()
    return info


def contact(rig, bone, first, last, offset=(0,0,0), relative_to=None):
    """Measure evaluated bone-local marker drift over one continuous plant in scene units."""
    if last < first:
        raise ValueError('Contact interval reversed')
    sc = bpy.context.scene
    old = (sc.frame_current, sc.frame_subframe)
    samples = []
    try:
        for frame in range(first, last+1):
            sc.frame_set(frame)
            dg = bpy.context.evaluated_depsgraph_get()
            arm = rig.evaluated_get(dg)
            point = arm.matrix_world @ arm.pose.bones[bone].matrix @ Vector(offset)
            if relative_to is not None:
                point = relative_to.evaluated_get(dg).matrix_world.inverted() @ point
            if not samples:
                anchor = point.copy()
            samples.append(dict(frame=frame, position=list(point), drift=(point-anchor).length))
    finally:
        sc.frame_set(old[0], subframe=old[1])
    return dict(bone=bone, peak=max(samples,key=lambda s:s['drift']), samples=samples)


if __name__ == '__main__':
    import argparse, sys
    parser = argparse.ArgumentParser()
    parser.add_argument('directory')
    parser.add_argument('--frames', type=int, nargs='+')
    parser.add_argument('--samples', type=int, default=12)
    parser.add_argument('--percent', type=int, default=50)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    capture(args.directory,args.frames,args.samples,args.percent)
