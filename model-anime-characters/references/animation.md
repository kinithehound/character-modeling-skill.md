# Rigging and animation in Blender

## Preserve the existing character

- Inspect the rest pose, object and armature transforms, bone rolls, constraints, rotation modes, drivers, weights, corrective keys, actions, NLA tracks and target mapping. Record the frame rate, frame range and root-motion convention. Work on a duplicate with its own action. Never rebind or apply transforms blindly to an animated asset.
- Decide which controls own position, rotation, gaze and expression. Keep bones that deform skin separate from the controls used for posing. Use named left and right pairs and organize by purpose. Confirm units and evaluate with the actual mesh visible.
- Make new controls neutral in local pose space. Use rest transforms or an offset parent so location and rotation reset to zero, quaternion to identity and scale to one. Respect existing nonzero rig defaults and custom properties. Test reset before adding keys. Avoid changing bind matrices to achieve a clean reset.
- In Edit Mode establish joint centers and rolls. In Pose Mode test local axes and limits. Set up the root, pelvis, spine, neck and head, then limbs and extremities. Preserve a slight knee and elbow bend where appropriate. Give an IK chain an independent goal, explicit chain length and a stable pole target outside the chain. Test straightening and crossing the body. Use FK for free swings, IK for contacts. Match transforms in the same space and key the switch so limbs stay in place.
- Rigid parts can follow a bone or use a single full influence. For flexible areas, initialize only unweighted regions. Automatic weights can overwrite existing groups. Check vertices with missing or stray influences, normalize deform groups, keep control bones non-deforming and check the exporter's influence limit. Test single joints and combinations from both sides. Correct pivots and weights before sculpting corrective shapes.

## Character-specific stress tests

- Test looking up, down, sideways and tilting with the torso moving. Watch throat volume, neck seams, hair roots, ear coverage and cheek drift. Keep cheek controls in head space. Check a jaw hinge near the jaw joint, a chin control following the jaw with localized influence, upper teeth following the skull and lower teeth following the jaw.
- Inspect blinks with extreme gaze, lid clearance, asymmetric brows, mouth closure and A/I/E/U/O transitions. Test simultaneous smile, speech and head rotation. Check that tracking and animation do not double-drive the same transform.
- Pin the roots of bangs and ears. Anchor a tail chain at the pelvis, propagate rotation through successive joints and reduce extremes near collision. Give tips lag and recovery. Keep procedural variation bounded and repeatable with a recorded seed. Test collisions, silhouette and loop continuity with the body in motion.

## Animate in editable passes

1. Establish the action's intent, timing, camera and contact schedule. Map reference poses to frames at the delivery rate. Use sketches, recorded movement or annotated reference when available. Specify which hand or foot carries weight. Separate root travel from in-place motion.
2. Block readable extremes and holds with sparse keys on neutral controls. Use constant interpolation while checking poses. For walking, mark left contact, loading, passing, rise and opposite contact. Move the pelvis over the supporting foot and coordinate chest rotation, head and opposing arm swing. Preserve intentional asymmetry.
3. Add breakdowns for changes in direction and contact transitions. Adjust the timing in the Dope Sheet, then refine spacing in the Graph Editor. Inspect motion paths for the hips, wrists, head and feet. Fix quaternion sign jumps, Euler flips, overshoot, knee pops and unmotivated speed changes individually. Avoid smoothing through impacts.
4. Add overlapping movement from torso to extremities, with separate timing for hair and tail. Play through at delivery speed, inspect fast sections slowly and step through contacts one frame at a time. In background mode render a small Cycles sequence and inspect consecutive frames. If real-time playback cannot be checked, disclose that limit.
5. For a loop, compare the first pose with the wrap pose in the intended root space. Compare incoming and outgoing velocities and play two cycles. Exclude the duplicate terminal pose from repeated playback where the player includes both ends.
6. After every attempt apply the capture and revision procedure in SKILL.md. Include start, key poses, contacts, problematic in-betweens and end. Keep a fixed camera and add profile, closeup or ground-level views when needed. Correct the earliest cause and repeat the same checks.

## Measure contacts

Use review.contact in Blender Python after review.start(). Supply the evaluated deform bone and a marker offset in that bone's local coordinates, measured from its head. An empty offset tracks the bone head. Track the actual contact point, such as heel or toe, during each interval when that point should remain still.

```python
import bpy
rig = bpy.data.objects["Rig"]
result = review.contact(rig, "DEF_foot.L", 8, 14, offset=(0, .12, -.04))
print(result["peak"], result["samples"])
```

Replace the example names, interval and offset. Use relative_to=platform_object for a moving support. Measure in world space after adding root travel for a treadmill-style cycle. Split heel roll and toe pivot into separate tests. Drift is displacement from first contact in Blender units in the chosen coordinate system. Account for scene scale and any scaled support. Check height against the ground separately. A constant offset above the floor can have zero drift. Inspect the rendered sole for deformation and penetration.

## Export safely

Retain the control rig, drivers and sparse keys in the editable source. Bake the evaluated result onto an export copy if the target cannot interpret constraints or drivers. Include required morphs, correct action ranges and sample rate. Reimport in a fresh scene and compare resting geometry, contacts, critical poses, frame count, root displacement and loop seam. Check playback in the destination when available. Keep Blender-only behavior clearly identified.

## Further reading

- [Jason Harlow's Blender lesson](https://www.scribd.com/document/664527584/AnimRig-Blender3d) covers parenting, timing, spacing, skinning and FK/IK. Check key bindings against the installed version.
- [Blender Studio rigging](https://studio.blender.org/training/rigging-fundamentals/) and [animation](https://studio.blender.org/training/animation-fundamentals/) outline exercises from skeleton setup to character acting.
- [Blender on weights](https://docs.blender.org/manual/en/latest/animation/armatures/skinning/parenting.html), [IK chains](https://docs.blender.org/manual/en/latest/animation/constraints/tracking/ik_solver.html), [motion paths](https://docs.blender.org/manual/en/latest/animation/motion_paths.html) and [baking](https://docs.blender.org/manual/en/latest/editors/nla/editing/strip.html) describe the relevant controls.
- [Animation Mentor's walk cycle](https://www.animationmentor.com/blog/tutorial-animating-human-walk-cycle/) demonstrates posing, weight shifts and polishing in Maya. Apply the motion principles in Blender.
- [Kiaran Ritchie's Clay Graph discussion](https://x.com/kiaran_ritchie/status/2132892169233158294) motivates working with neutral controls and checking edits immediately. Use Blender's own actions, controls and evaluated transforms here.
