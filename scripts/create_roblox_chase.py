"""Generate a standalone Blender 4.2+ cinematic. Run with Blender Python or pip bpy."""
import bpy, math, os
from mathutils import Vector
from math import radians as R, sin, pi
OUT = os.path.abspath('animations/roblox_chase')
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for data in list(bpy.data.materials): bpy.data.materials.remove(data)

def mat(name, color, metal=0, rough=.45, emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1); p.inputs['Emission Strength'].default_value=emission
    return m
black=mat('Platform | charcoal',(.012,.016,.023),.45,.3)
yellow=mat('Classic yellow skin',(.98,.65,.065)); blue=mat('Classic blue shirt',(.035,.22,.75))
green=mat('Classic green trousers',(.18,.38,.055)); ink=mat('Face ink',(.008,.008,.012))
monster_mat=mat('Obsidian monster',(.06,.025,.035),.35,.32)
red=mat('Monster eyes | emission',(.95,.018,.025),emission=8)
white=mat('Ivory teeth',(.8,.74,.57)); cyan=mat('Platform edge lights',(.04,.6,.9),emission=4)
scar=mat('Scratches | non graphic',(.26,.075,.025))

def empty(name, parent=None, loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o); o.parent=parent; o.location=loc
    return o

def box(name, loc, size, material, parent=None, bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object; o.name=name; o.parent=parent; o.location=loc; o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Soft manufactured edges','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def key(o, f, loc=None, rot=None):
    if loc is not None: o.location=loc; o.keyframe_insert(data_path='location',frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert(data_path='rotation_euler',frame=f)

def humanoid(name, scale, pos, evil=False):
    root=empty(name,loc=pos); root.scale=(scale,)*3
    torso=empty(name+' | torso',root)
    box(name+' | shirt',(0,0,.9),(2,1,1.8),monster_mat if evil else blue,torso)
    neck=empty(name+' | neck',torso,(0,0,2.4))
    box(name+' | head',(0,0,0),(1.15,1.05,1.1),monster_mat if evil else yellow,neck,.12)
    for x in [-.25,.25]: box(name+' | eye',(x,-.542,.12),(.17,.035,.19),red if evil else ink,neck,.025)
    if evil:
        box('Monster | mouth',(0,-.544,-.22),(.8,.035,.22),ink,neck)
        for x in [-.3,-.1,.1,.3]: box('Monster | tooth',(x,-.57,-.2),(.1,.05,.17),white,neck,.01)
        for x in [-.45,.45]:
            bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=.18,radius2=0,depth=.9)
            horn=bpy.context.object; horn.name='Monster | horn'; horn.parent=neck; horn.location=(x,0,.85); horn.data.materials.append(monster_mat)
    else:
        box('Worried mouth',(0,-.545,-.24),(.35,.025,.055),ink,neck,.015)
        for x in [-.25,.25]:
            brow=box('Angled brow',(x,-.55,.3),(.28,.03,.05),ink,neck,.01); brow.rotation_euler.y=.25 if x<0 else -.25
        for z in [-.02,-.12]:
            scratch=box('Cheek scratch',(.43,-.552,z),(.15,.02,.025),scar,neck,.005); scratch.rotation_euler.y=-.5
    limbs=[]
    for side,x in [('L',-1.5),('R',1.5)]:
        p=empty(name+' | shoulder '+side,torso,(x,0,1.65)); box(name+' | arm '+side,(0,0,-.8),(.9,.9,1.8),monster_mat if evil else yellow,p); limbs.append(p)
    for side,x in [('L',-.52),('R',.52)]:
        p=empty(name+' | hip '+side,root,(x,0,0)); box(name+' | leg '+side,(0,0,-1),(1,.95,2),monster_mat if evil else green,p); limbs.append(p)
    return root,torso,neck,limbs

box('BLACK PLATFORM',(0,-12,-.35),(22,92,.7),black,bevel=.15)
for x in [-10.8,10.8]:
    box('Cyan edge',(x,-12,.025),(.06,92,.04),cyan,bevel=.01)
    for y in range(-52,33,7):
        box('Runway marker',(x*.93,y,.015),(.5,1.3,.025),cyan,bevel=.01)
player,torso,head,limbs=humanoid('PLAYER | standard Roblox block proportions',1,(0,0,2.05))
monster,mt,mh,ml=humanoid('GIANT | pursuing monster',3.1,(0,19,6.25),True)
# Belly/front is local -Y. +90 degrees about X puts face and stomach DOWN.
beats=[(1,(0,1,10),(.35,0,-.1)),(18,(0,.4,5.6),(.95,0,.05)),
(32,(0,0,.64),(pi/2,0,0)),(36,(0,-.12,.76),(1.48,0,.03)),(43,(0,-.15,.64),(pi/2,0,0)),
(62,(0,-.15,.64),(pi/2,0,0)),(90,(0,-.25,1.12),(1.05,0,-.04)),
(119,(0,-.3,1.5),(.48,0,-.08)),(149,(0,-.4,2.05),(.18,0,-.10)),
(168,(0,-.4,2.05),(.2,0,-.08)),(202,(0,-.4,2.05),(.1,0,-.15)),(219,(0,-.5,2.08),(.22,0,0))]
for f,loc,rot in beats: key(player,f,loc,rot)
for f,angle in [(1,0),(62,0),(90,0),(149,.1),(168,.35),(185,2.1),(205,2.1),(219,.1),(240,0),(480,0)]:
    key(head,f,rot=(0,0,angle)); key(torso,f,rot=(0,0,angle*.16))
# Asymmetric recovery: brace with both hands, one knee tucked, sore left arm.
poses=[(1,[-.5,.1,.15,-.3]),(18,[-1.8,-1.65,.1,-.2]),(32,[0,0,.05,-.08]),
(62,[0,0,.05,-.08]),(90,[-1.05,-1.05,.5,.4]),(119,[-.65,-.8,.5,.55]),
(149,[-.8,.1,-.1,.08]),(168,[-.7,.1,0,0]),(205,[-.6,.1,0,0]),(219,[-.3,.3,0,0])]
for f,angles in poses:
    for i,p in enumerate(limbs): key(p,f,rot=(angles[i],0,(-.12 if i==0 else .1 if i==1 else 0)))
# Full stride cycles; constant ground speed, smooth sinusoidal swing and double footfall bob.
for f in range(220,481,3):
    t=(f-220)/24; phase=t*2*pi*2.25; y=-.5-t*3.35
    key(player,f,(0,y,2.05+.10*(1-math.cos(phase*2))),(.22,0,.045*sin(phase)))
    for i,p in enumerate(limbs):
        a=sin(phase+(pi if i%2 else 0))*(.85 if i<2 else .8)
        if i<2: a=-a-.15
        key(p,f,rot=(a,0,(-.1 if i==0 else .1 if i==1 else 0)))
# Monster notices, leans into the chase, then accelerates; remains behind player.
for f,y,z,pitch in [(1,19,6.25,0),(150,19,6.25,0),(180,16,6.25,.08),(210,13,6.25,.15),(239,10,6.25,.19)]:
    key(monster,f,(0,y,z),(pitch,0,0))
for f in range(240,481,4):
    t=(f-240)/24; ph=t*2*pi*1.35
    key(monster,f,(0,10-t*3.65,6.25+.22*(1-math.cos(ph*2))),(.19,0,.035*sin(ph)))
    for i,p in enumerate(ml): key(p,f,rot=(sin(ph+(pi if i%2 else 0))*(.55 if i<2 else -.6),0,(-.2 if i==0 else .2 if i==1 else 0)))
# Camera is animated on a continuous path; no abrupt cuts.
bpy.ops.object.camera_add(); camera=bpy.context.object; camera.name='CAMERA | cinematic continuous take'
scene=bpy.context.scene; scene.camera=camera; camera.data.lens=38
focus=empty('Camera animated focus')
con=camera.constraints.new('TRACK_TO'); con.target=focus; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
for f,loc,target,lens in [
(1,(12,-18,10),(0,1,5),38),(32,(10,-17,7),(0,0,1.5),42),
(80,(9,-15,6),(0,0,1.4),44),(149,(10,-15,7),(0,1,3),38),
(185,(19,-24,12),(0,7,6.5),30),(219,(19,-25,12),(0,5,6),30),
(300,(17,-31,10),(0,-7,5),32),(390,(17,-44,10),(0,-19,5),32),
(480,(17,-57,10),(0,-32,5),32)]:
    key(camera,f,loc); key(focus,f,target); camera.data.lens=lens; camera.data.keyframe_insert(data_path='lens',frame=f)

def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.name=name
    o.data.energy=power; o.data.color=color; o.data.shape='DISK'; o.data.size=size
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for y in [15,-5,-25,-45]:
    area('Cool overhead',(3,y,18),3400,(.48,.68,1),12,(0,y,0))
    area('Warm face key',(-8,y-6,9),2100,(1,.68,.36),9,(0,y,3))
    area('Red monster rim',(1,y+10,13),2800,(1,.035,.065),8,(0,y,5))
scene.world.color=(.035,.035,.035)
scene.world.use_nodes=True; bg=scene.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.025,.04,.07,1); bg.inputs[1].default_value=.4
scene.render.engine='CYCLES'; scene.cycles.samples=24
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=480
scene.view_settings.view_transform='AgX'
# Prevent Bezier overshoot on impacts and holds. Locomotion uses densely sampled smooth poses.
for owner in list(bpy.data.objects)+[camera.data]:
    if owner.animation_data and owner.animation_data.action:
        for fc in owner.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.handle_left_type='AUTO_CLAMPED'; k.handle_right_type='AUTO_CLAMPED'
for f,label in [(1,'01 FALL'),(32,'02 FACE AND BELLY IMPACT'),(62,'03 HURT / PUSH UP'),(149,'04 INJURED STAND'),(185,'05 LOOK BACK / GIANT REVEAL'),(220,'06 RUN'),(240,'07 MONSTER CHASE')]:
    scene.timeline_markers.new(label,frame=f)
text=bpy.data.texts.new('READ ME | scene guide')
text.write('STANDARD ROBLOX character, not baby. 20 seconds / 24 FPS. Front is -Y; face and belly point down at frame 32. Timeline markers describe story beats. All character parts, camera and monster are editable keyframes. Space: playback; Numpad 0: camera; Ctrl F12: render animation. Single-segment classic Roblox limbs intentionally retained. No external assets required.\n')
# Bake conservative floor clearance across the whole shot, including the recovery transition.
# This prevents hands/legs clipping into the black platform between the authored poses.
for root, prefix in [(player, 'PLAYER'), (monster, 'GIANT')]:
    meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefix)]
    samples=[]
    for frame in range(1,481):
        scene.frame_set(frame)
        low=min((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
        location=root.location.copy(); location.z += max(0, .025-low)
        samples.append((frame,location))
    for frame,location in samples: key(root,frame,location)
    for curve in root.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.handle_left_type='AUTO_CLAMPED'; point.handle_right_type='AUTO_CLAMPED'
scene.render.film_transparent=False
scene.render.image_settings.file_format='PNG'
scene.frame_set(205)
for screen in bpy.data.screens:
    for space_area in screen.areas:
        if space_area.type=='VIEW_3D':
            space_area.spaces.active.region_3d.view_perspective='CAMERA'
scene.render.image_settings.file_format='PNG'; scene.render.filepath=OUT+'/preview.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/roblox_fall_monster_chase.blend')
scene.render.resolution_percentage=65
bpy.ops.render.render(write_still=True)
print('SAVED', OUT)
