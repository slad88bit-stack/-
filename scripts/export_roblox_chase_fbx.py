"""Export the entire Roblox cinematic as a baked FBX (Blender 4.2+)."""
import os
import bpy

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
folder = os.path.join(root, 'animations', 'roblox_chase')
bpy.ops.wm.open_mainfile(filepath=os.path.join(folder, 'roblox_fall_monster_chase.blend'))
scene = bpy.context.scene
scene.frame_set(1)
# Bake the camera's tracking constraint as well as all parented character transforms.
bpy.ops.export_scene.fbx(
    filepath=os.path.join(folder, 'roblox_fall_monster_chase.fbx'),
    use_selection=False,
    object_types={'EMPTY', 'MESH', 'CAMERA', 'LIGHT', 'ARMATURE'},
    apply_unit_scale=True,
    axis_forward='-Z', axis_up='Y',
    use_mesh_modifiers=True,
    bake_anim=True,
    bake_anim_use_all_actions=False,
    bake_anim_use_nla_strips=False,
    bake_anim_force_startend_keying=True,
    bake_anim_step=1.0,
    bake_anim_simplify_factor=0.0,
    add_leaf_bones=False,
    path_mode='AUTO',
)
# Smoke-test a fresh import: geometry and sampled animation must survive export.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(folder, 'roblox_fall_monster_chase.fbx'))
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
animated = [o for o in bpy.data.objects if o.animation_data and o.animation_data.action]
assert meshes and animated, 'FBX did not preserve geometry/animation'
player = bpy.data.objects.get('PLAYER | standard Roblox block proportions')
assert player and player.animation_data
bpy.context.scene.frame_set(32)
impact = player.matrix_world.translation.copy()
bpy.context.scene.frame_set(480)
finish = player.matrix_world.translation.copy()
assert (finish - impact).length > 10, 'Player movement was not preserved'
print(f'FBX reimport OK: {len(meshes)} meshes, {len(animated)} animated objects; player moves {(finish-impact).length:.2f} units')
