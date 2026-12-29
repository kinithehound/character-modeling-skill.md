---
name: model-anime-characters
description: Model, rig, animate and check stylized or anime characters and VTuber avatars in Blender. Use for reference fitting, faces, modular hair, weight painting, IK/FK, keyframing, animation cleanup, Cycles previews and GLB export for Godot or Unity. Capture and inspect every Blender attempt.
---

# Anime character modeling

Start with the requested deliverable and the existing asset. For an edit, make a working copy, inventory object names, transforms, scale, materials, UVs, skin, morphs and animations, then isolate the requested part. Keep approved shapes and rig interfaces intact. For a critique, inspect the inputs and give findings without changing files.

## Use Cycles and inspect every attempt

Apply these rules throughout Blender work on a working copy. Use Cycles for every scene, preview render, animation, export check and delivered Blender file. Set it immediately after opening, creating or resetting a scene and check again before rendering or saving. Keep this local to the working session. If GPU rendering fails, retry Cycles on CPU. If Cycles itself is unavailable, report that limitation and continue independent checks. Never silently substitute another renderer.

Use the bundled scripts directory as FORMS_DIR. In Blender Python start the session guard before edits. Re-run it after file loads and factory resets. It checks all scenes on dependency updates, renders and saves.

```python
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["FORMS_DIR"])
import review
review.start()
```

1. Frame the subject, set usable light and save a baseline before changing existing work. Keep a fixed comparison camera, scale, frame and lighting. Use a temporary inspection camera when needed. Preserve the artist's original camera and render settings apart from the Cycles requirement.
2. After **every try** that produces a visible result, including failed attempts and corrections, capture the Blender window and a Cycles preview before making the next edit. In the UI, show the relevant viewport, pose or graph, allow redraw and use review.capture. If the screenshot operator fails, capture the Blender window manually and retain the Cycles preview. In background mode use numbered Cycles PNGs as the visual record and label them as renders. If a crash prevents capture, record the error and retry from the last good state.
3. Call `review.capture("checks/try-001", frames=[1, 7, 13], samples=12, percent=50)` with a fresh directory for each attempt. Adapt frames to the action or omit frames for the current still. Use a new directory for additional angles. For a saved working file with a camera, use the command below. Render the full shot at the requested settings for delivery. Small, low-sample previews serve inspection only.
4. Open the captures and compare against the references and the previous attempt. Inspect silhouettes, seams, anatomy, intersections, hair and ear coverage, shading and framing. For movement inspect poses, arcs, contacts and in-betweens. Increase samples or magnification when the result is ambiguous. Check that each capture actually shows the change. A valid file or a passing metric alone cannot approve a result.
5. Record the frame, observed defect, planned fix and decision in a short note beside each review.json. Fix each visible problem, recapture the same views and inspect for regressions. Revert failed changes when useful. Continue until the intended result holds or a specific blocker remains. Report unresolved issues honestly. Keep intermediate captures in scratch unless requested.

```sh
blender -b working.blend --python-exit-code 1 -P "$FORMS_DIR/review.py" -- checks/try-002 --frames 1 7 13
```

## Rig and animate

Read [the animation guide](references/animation.md) before rigging, skinning, posing, animation, retargeting or motion cleanup. Protect existing rigs. Establish resettable controls, block readable poses, check weight and timing, polish curves and inspect secondary movement. Use review.contact to measure unwanted slide at planted points. Check the evaluated exported motion and keep the editable action.

## Set up the reference

1. Identify canonical art, target pose, height or unit, intended camera distance, export format and any performance budget. Use observed proportions when height is unknown and disclose any scale chosen. Distinguish measured, reconstructed and invented surfaces.
2. For a new full body, prefer a consistent neutral T or A pose across front, profile and three-quarter views. Add back and detail views when available. Keep the existing bind pose on rigged work. With a single view, infer depth conservatively and show the uncertain side. Treat generated supporting views as hypotheses.
3. Separate guides for the hairless head and body, facial pieces, hair masses, costume and accessories. Keep all layers registered, including transparent margins. Use safe opaque base clothing for body guides. Note the eye line, chin, crown without hair, neck base, shoulder, elbow, wrist, pelvis, knee, ankle and sole. Check left and right by character side.
4. In Blender use metres, +Z up, face toward -Y and camera at +X for a nose-left profile. For existing work adapt guides to its coordinate frame. Align scale to two shared landmarks before matching horizontal positions. Use a real depth origin such as the neck axis in profile. Fix discrepancies in pose, perspective, crop and mirror direction first. Do not treat a perspective rendering as orthographic evidence.

## Build from large to small

- Block the skull, jaw, ribcage, pelvis and limb axes before detail. Match widths in front and depths in profile at the same heights. Reserve the oblique view for checking cheek projection, forehead, shoulder sockets, chest depth and hair clearance. Compare negative spaces such as the gap between arm and torso. Correct the largest silhouette discrepancy first.
- Use the loft below for a starting cage. Sculpt away the elliptical cross sections at cheeks, chin, temples, clavicles and joints. Connect deforming surfaces with deliberate edge flow around mouth, eyes, shoulders, hips, knees and elbows. Move poles away from folds. Test flexion before adding supporting loops. Preserve editability with unapplied modifiers on the source when practical.
- Fit eye corners and lid arcs before iris, lashes and eyebrows. Match visible iris fraction and gaze in front and oblique views. Check nose, lips, jaw and eye depth in profile. Wrap eye details to the orbital surface. Test blinks, smiles and open jaw on a rigged face, including lid penetration and jaw weights. Preserve vertex order on morph-bearing meshes. Refine expression after likeness.
- Build the hair in a separate collection. Fit a scalp shell, part, back volume, side layers, then fringe. Trace each significant lock from root through bends to tip in the available views. Identify the same physical lock by its overlaps and parting. Pair points by features along the path, especially where a curl doubles back. Estimate hidden segments explicitly.
- Sweep a flattened section along each centerline. Fit width to the visible outline, depth to the profile and roll to the planes of the lock. Insert samples at bends, taper to a tiny positive cap and check the inner bend for folding. Overlap roots inside the cap, preserve intentional gaps between tips and check both temples. Inspect a fringe-off version for an intact forehead. When profile views reveal scalp through a bob, stagger an inner set of broader, darker locks behind the gaps while leaving the tips separate. Name parts by group and character side. Simplify internal strands before sacrificing the outer contour.
- For animal-eared designs follow the user's ear and hair rules. Keep only the intended ears, cover the whole human-ear region on both sides with existing side layers and preserve hair endpoints. Inspect profiles, back, obliques and tilt. If the cut cannot cover the region without changing its length, resolve the design conflict with the user.
- Fit clothes over the tested body with clearance at moving joints. Give removable pieces independent geometry and compatible pivots or weights. Keep a complete editable base when producing clipped export variants.

## Use the bundled helpers

Resolve the scripts beside this file. If delivered as a cloud package, read the required script resources (check_glb.py also imports review.py) from its bundle and materialize in a working directory. Run in Blender Python. Set the environment variable FORMS_DIR to the absolute scripts directory. Example for a new scene with synthetic landmarks in pixels, origin at neck height and 1000 pixels per metre.

```python
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["FORMS_DIR"])
import review
review.start()
from forms import match, project, loft, lock
cal = (200, 300, 1000)
points = match([(200,65),(212,85),(224,125)],
               [(135,65),(109,85),(100,125)], cal, cal, tolerance=.002)
print([project(p,45,cal) for p in points])
strand = lock("Fringe.01", [(*p,*shape) for p,shape in zip(points,
               [(.011,.006,0),(.018,.008,8),(.0005,.0003,12)])])
skull = loft("Head.Guide", [(.02,-.03,.03,-.07,.015),
             (.12,-.08,.08,-.09,.09),(.21,-.064,.064,-.066,.065),
             (.24,-.02,.02,-.02,.02)])
```

- Supply separate calibration tuples (origin pixel u, origin pixel v, pixels per metre) to match. Use flip_side=True for nose-right. Choose a tolerance based on pixel uncertainty. Compare projected points at the actual camera yaw against independent image clicks, record residuals in pixels and correct mismatches. Never infer a match score from a render of the model itself.
- Supply increasing (z, left x, right x, front y, back y) to loft. Supply (x, y, z, half width, half thickness, absolute roll degrees) to lock. Set width_axis transverse to the initial tangent, such as (0,1,0) for a side lock. Both accept sides, material and collection. Each generates an editable mesh with local strip UVs and end caps. Repack before sharing a texture atlas. Inspect intersections and stretch manually.

## Verify the result

Save an editable source before applying anything for export. Export only intended objects and their needed rig, with portable materials. Use the requested budget and count after modifiers and triangulation. In a fresh process run the following with a new output directory. Always capture six Cycles views for this export check. Use review.capture separately for animated frames. Set --samples 96 for cleaner renders when the default 12 samples are noisy. Add --budget N only for a real triangle limit.

```sh
blender -b --factory-startup --python-exit-code 1 -P "$FORMS_DIR/check_glb.py" -- model.glb review --pixels 512
```

Read report.json and inspect the six renders. Check names, counts, dimensions, UVs, materials, morphs and rig versus source. Investigate collapsed triangles, winding and open edges. UV seams and imported split normals can produce apparent boundaries, so confirm on the source. The report counts imported mesh objects in their base state. Inspect instancing, transparency, missing textures, self-intersections, clipping and deformation separately. Test in the target engine when requested or available. Report the actual test, remaining estimates and untested behavior. Label a blockout, static mesh or rig accurately.

Method inspiration comes from [Yukichi's layered character study and replies](https://x.com/fe_yukichi/status/2132050622853820553). Treat its approximate 60k triangle count as one example. The Blender implementation here is independent.
