# Quick clay check of the kit from the R2 camera. Blender -b unreal/blender/r2_kit.blend -P unreal/blender/preview.py -- out.png
import bpy, os, sys, json, math
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); L = json.load(open(ROOT + '/kit/layout.json')); s = bpy.context.scene
for n in L['meshes']: bpy.data.objects[n].hide_render = True
for p in L['layout']:
    o = bpy.data.objects.new('i', bpy.data.objects[p['mesh']].data); s.collection.objects.link(o); o.location = p['loc']; o.rotation_euler[2] = math.radians(p['rz']); o.scale = [p['scale']] * 3
C = dict(Lime=(.8, .77, .7), Ochre=(.7, .45, .18), Stone=(.5, .37, .25), Cedar=(.25, .1, .05), Wood=(.2, .13, .08), Cobble=(.4, .35, .3), Blue=(.1, .25, .6), Terra=(.5, .2, .1), Leaf=(.1, .3, .05), Iron=(.05, .05, .05), Cable=(.02, .02, .02))
for m in bpy.data.materials: m.diffuse_color = (*next((c for k, c in C.items() if k in m.name), (.5, .5, .5)), 1)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = (0, 0, 1.3); c.data.lens = 28; c.data.sensor_width = 36; c.rotation_euler = (math.radians(96.1), 0, math.radians(-11.6))
r = s.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x, r.resolution_y = 1376, 768; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True; s.display.shading.show_shadows = True; s.display.light_direction = (-.5, -.3, .8); s.display.shading.color_type = 'MATERIAL'
r.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
