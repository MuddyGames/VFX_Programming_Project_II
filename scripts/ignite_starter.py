"""
VFX Programming: Practical 10 and Step 6: Ignite starter (Project 02)

This is where it all comes together. Step 5s spiky ball meets Step 3s
loop maths, and the result is on fire (procedurally .... no need to call fire brigade).

= seed mesh -> Distribute Points on Faces -> Instance on Points (flame spikes)

Spike size is driven by modifier inputs (Progress, Density, Flame Height,
Flicker, Seed) and by looping noise, so the animation repeats seamlessly.

It deletes everything in the scene before it builds, so run it in a new
file.... not in your Project 01 file, unless you fancy starting that again.
make scene runs it for you and saves blend/ignite.blend.

Tested with Blender 5.3. This is a starting point, not a finished project: make it your own.
"""
import math
import sys

import bmesh
import bpy

# ---------------------------------------------------------------------------
# Settings: change these to suit your project (go on! they wont bite ya)
# ---------------------------------------------------------------------------
FPS = 24
LOOP_FRAMES = 240            # 240 frames at 24 fps = 10 seconds, absolute minimum for Project 02
RES_X, RES_Y = 1920, 1080
FLAME_COLOUR = (1.0, 0.35, 0.05, 1.0)      # orange. Try something else...its your fire


# ---------------------------------------------------------------------------
# Helpers (no need to touch these, they grand as they are)
# ---------------------------------------------------------------------------
def sock(sockets, *names):
    """Return the first enabled socket matching one of the names.
    Blender renames sockets between versions ('Fac' became 'Factor') just to
    keep everyone on their toes, so this tries each name in turn."""
    for name in names:
        for s in sockets:
            if s.name == name and getattr(s, "enabled", True):
                return s
    raise KeyError(f"No socket named {names}")


def math_node(nodes, op, x, y, value=None):
    """Add a Math node (same helper as in Step 3)."""
    n = nodes.new("ShaderNodeMath")
    n.operation = op
    n.location = (x, y)
    if value is not None:
        n.inputs[1].default_value = value
    return n


def set_input(mod, socket, value, frame=None):
    """Set (and optionally keyframe) a Geometry Nodes modifier input.
    Same helper as Step 2.... works on old and new Blender versions."""
    ident = socket.identifier                       # e.g. "Socket_1"
    if hasattr(mod, "properties"):                  # Blender 5.2 and later
        prop = getattr(mod.properties.inputs, ident)
        prop.value = value
        if frame is not None:
            prop.keyframe_insert("value", frame=frame)
    else:                                           # Blender 4.0 - 5.1
        mod[ident] = value
        if frame is not None:
            mod.keyframe_insert(data_path=f'["{ident}"]', frame=frame)


def emission_material(name, colour, strength):
    """A material that glows. Strength too high and it all goes white -
    there is such a thing as too much of a good thing."""
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:                           # Blender 4.x needs this
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = colour
    emit.inputs["Strength"].default_value = strength
    emit.location = (-250, 0)
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def principled_material(name, colour, roughness=0.6):
    """A plain and very sensible material for the seed. Not every object needs a glow."""
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = colour
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


# ---------------------------------------------------------------------------
# 1. Geometry Nodes group: "Ignite" (Step 5 with notions)
# ---------------------------------------------------------------------------
def build_ignite_group(flame_mat):
    group = bpy.data.node_groups.new("Ignite", "GeometryNodeTree")
    group.is_modifier = True
    iface = group.interface

    # Modifiable inputs: dials on the modifier panel (Step 2)
    iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")

    def add_input(name, kind, default, lo, hi):
        s = iface.new_socket(name, in_out="INPUT", socket_type=kind)
        s.default_value, s.min_value, s.max_value = default, lo, hi
        return s

    inputs = {
        "Progress":     add_input("Progress", "NodeSocketFloat", 1.0, 0.0, 1.0),
        "Density":      add_input("Density", "NodeSocketFloat", 150.0, 0.0, 2000.0),
        "Flame Height": add_input("Flame Height", "NodeSocketFloat", 0.45, 0.0, 5.0),
        "Flicker":      add_input("Flicker", "NodeSocketFloat", 0.6, 0.0, 1.0),
        "Seed":         add_input("Seed", "NodeSocketInt", 0, 0, 10000),
        "Loop Frames":  add_input("Loop Frames", "NodeSocketInt", LOOP_FRAMES, 1, 10000),
    }

    iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    nodes, links = group.nodes, group.links
    g_in = nodes.new("NodeGroupInput");   g_in.location = (-1400, 0)
    g_out = nodes.new("NodeGroupOutput"); g_out.location = (900, 0)

    #  Scatter points over the seed mesh (Step 5) 
    dist = nodes.new("GeometryNodeDistributePointsOnFaces"); dist.location = (-900, 300)
    links.new(sock(g_in.outputs, "Geometry"), sock(dist.inputs, "Mesh"))
    links.new(sock(g_in.outputs, "Density"), sock(dist.inputs, "Density"))
    links.new(sock(g_in.outputs, "Seed"), sock(dist.inputs, "Seed"))

    # Flame spike: a cone wearing the glowing material
    cone = nodes.new("GeometryNodeMeshCone"); cone.location = (-900, 0)
    sock(cone.inputs, "Radius Top").default_value = 0.0
    sock(cone.inputs, "Radius Bottom").default_value = 1.0
    sock(cone.inputs, "Depth").default_value = 1.0
    cone_mat = nodes.new("GeometryNodeSetMaterial"); cone_mat.location = (-700, 0)
    sock(cone_mat.inputs, "Material").default_value = flame_mat
    links.new(sock(cone.outputs, "Mesh"), sock(cone_mat.inputs, "Geometry"))

    # Loop maths from Step 3 ....told you it would come in handy
    #     angle = 2*pi * (frame - 1) / Loop Frames
    time = nodes.new("GeometryNodeInputSceneTime"); time.location = (-1400, -400)
    sub = math_node(nodes, "SUBTRACT", -1200, -400, 1.0)
    div = math_node(nodes, "DIVIDE", -1050, -400)
    ang = math_node(nodes, "MULTIPLY", -900, -400, 2 * math.pi)
    cos = math_node(nodes, "COSINE", -750, -350)
    sin = math_node(nodes, "SINE", -750, -500)
    links.new(sock(time.outputs, "Frame"), sub.inputs[0])
    links.new(sub.outputs[0], div.inputs[0])
    links.new(sock(g_in.outputs, "Loop Frames"), div.inputs[1])
    links.new(div.outputs[0], ang.inputs[0])
    links.new(ang.outputs[0], cos.inputs[0])
    links.new(ang.outputs[0], sin.inputs[0])

    # Walk around a circle through the noise and you come back to where you
    # started, so the flicker loops exactly. No jump at the end...no awkward cut
    circle = nodes.new("ShaderNodeCombineXYZ"); circle.location = (-600, -400)
    links.new(cos.outputs[0], sock(circle.inputs, "X"))
    links.new(sin.outputs[0], sock(circle.inputs, "Y"))
    pos = nodes.new("GeometryNodeInputPosition"); pos.location = (-600, -600)
    offset = nodes.new("ShaderNodeVectorMath"); offset.location = (-450, -450)
    offset.operation = "ADD"
    links.new(sock(pos.outputs, "Position"), offset.inputs[0])
    links.new(sock(circle.outputs, "Vector"), offset.inputs[1])

    noise = nodes.new("ShaderNodeTexNoise"); noise.location = (-300, -450)
    noise.noise_dimensions = "3D"
    sock(noise.inputs, "Scale").default_value = 2.5
    links.new(offset.outputs[0], sock(noise.inputs, "Vector"))

    # flicker = 1 + Flicker * (noise - 0.5) * 2
    # (noise sits around 0.5, so this wobbles either side of 1: a bit bigger,
    #  a bit smaller, never the same twice.... well, until the loop comes round)
    centred = math_node(nodes, "SUBTRACT", -100, -450, 0.5)
    links.new(sock(noise.outputs, "Factor", "Fac"), centred.inputs[0])
    amount = math_node(nodes, "MULTIPLY", 50, -450)
    links.new(centred.outputs[0], amount.inputs[0])
    links.new(sock(g_in.outputs, "Flicker"), amount.inputs[1])
    double = math_node(nodes, "MULTIPLY", 200, -450, 2.0)
    links.new(amount.outputs[0], double.inputs[0])
    flicker = math_node(nodes, "ADD", 350, -450, 1.0)
    links.new(double.outputs[0], flicker.inputs[0])

    # Spike size: height = Progress * Flame Height * random * flicker --
    #  Progress 0 = not a spark to be seen, 1 = full blaze call the fire brigade!
    rand = nodes.new("FunctionNodeRandomValue"); rand.location = (-300, -150)
    rand.data_type = "FLOAT"
    sock(rand.inputs, "Min").default_value = 0.4
    sock(rand.inputs, "Max").default_value = 1.0
    links.new(sock(g_in.outputs, "Seed"), sock(rand.inputs, "Seed"))

    h1 = math_node(nodes, "MULTIPLY", -100, -150)
    links.new(sock(g_in.outputs, "Progress"), h1.inputs[0])
    links.new(sock(g_in.outputs, "Flame Height"), h1.inputs[1])
    h2 = math_node(nodes, "MULTIPLY", 50, -150)
    links.new(h1.outputs[0], h2.inputs[0])
    links.new(sock(rand.outputs, "Value"), h2.inputs[1])
    height = math_node(nodes, "MULTIPLY", 500, -200)
    links.new(h2.outputs[0], height.inputs[0])
    links.new(flicker.outputs[0], height.inputs[1])

    width = math_node(nodes, "MULTIPLY", 500, -50, 0.035)
    links.new(sock(g_in.outputs, "Progress"), width.inputs[0])

    scale = nodes.new("ShaderNodeCombineXYZ"); scale.location = (650, -100)
    links.new(width.outputs[0], sock(scale.inputs, "X"))
    links.new(width.outputs[0], sock(scale.inputs, "Y"))
    links.new(height.outputs[0], sock(scale.inputs, "Z"))

    # Instance the spikes, pointing outwards from the surface (Step 5) -
    inst = nodes.new("GeometryNodeInstanceOnPoints"); inst.location = (650, 250)
    links.new(sock(dist.outputs, "Points"), sock(inst.inputs, "Points"))
    links.new(sock(cone_mat.outputs, "Geometry"), sock(inst.inputs, "Instance"))
    links.new(sock(dist.outputs, "Rotation"), sock(inst.inputs, "Rotation"))
    links.new(sock(scale.outputs, "Vector"), sock(inst.inputs, "Scale"))

    # Keep seed mesh and add the spikes (Step 4 Join Geometry)
    join = nodes.new("GeometryNodeJoinGeometry"); join.location = (800, 100)
    links.new(sock(g_in.outputs, "Geometry"), sock(join.inputs, "Geometry"))
    links.new(sock(inst.outputs, "Instances"), sock(join.inputs, "Geometry"))
    links.new(sock(join.outputs, "Geometry"), sock(g_out.inputs, "Geometry"))

    return group, inputs


# ---------------------------------------------------------------------------
# 2. Scene: seed object, light, orbiting camera, render settings
# ---------------------------------------------------------------------------
def clear_scene():
    """Clear out what the last run made, so running it again gives you one
    effect and not a pile of them. Uses bpy.data rather than bpy.ops, so it
    behaves the same in the Scripting tab and from the command line."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    if "Ignite" in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups["Ignite"])
    for coll in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras,
                 bpy.data.materials, bpy.data.node_groups):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def new_object(name, data, scene, location=(0, 0, 0)):
    """Make an object from some data (mesh, light, camera) and put it in the scene."""
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    scene.collection.objects.link(obj)
    return obj


def build_scene():
    scene = bpy.context.scene
    clear_scene()
    scene.frame_start, scene.frame_end = 1, LOOP_FRAMES
    scene.render.fps = FPS
    scene.render.resolution_x, scene.render.resolution_y = RES_X, RES_Y
    scene.render.filepath = "//../render/frame_"
    scene.render.image_settings.file_format = "PNG"
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass

    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.02, 1)

    # Keyframe interpolation: we switch between Bezier (smooth) and Linear
    # (steady) below, then put your preference back the way we found it
    prefs = bpy.context.preferences.edit
    old_interp = prefs.keyframe_new_interpolation_type

    # Seed: the object that "ignites" (an icosphere built with bmesh, as in Step 4)
    mesh = bpy.data.meshes.new("IgniteSeed")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.3)
    bm.to_mesh(mesh)
    bm.free()
    seed = new_object("IgniteSeed", mesh, scene)
    seed.data.materials.append(principled_material("Seed", (0.05, 0.03, 0.02, 1)))

    flame = emission_material("Flame", FLAME_COLOUR, 2.5)
    group, inputs = build_ignite_group(flame)
    mod = seed.modifiers.new("Ignite", "NODES")
    mod.node_group = group

    # Animate Progress: 0 -> 1 -> 0, grows and dies back. Frame LOOP_FRAMES + 1
    # matches frame 1, so the loop is seamless. Bezier keys ease in and out.
    prefs.keyframe_new_interpolation_type = "BEZIER"
    set_input(mod, inputs["Progress"], 0.0, frame=1)
    set_input(mod, inputs["Progress"], 1.0, frame=1 + LOOP_FRAMES // 2)
    set_input(mod, inputs["Progress"], 0.0, frame=1 + LOOP_FRAMES)

    # Light: a warm point light that brightens with the flame. Mood lighting, so.
    light_data = bpy.data.lights.new("FlameLight", type="POINT")
    light_data.color = FLAME_COLOUR[:3]
    new_object("FlameLight", light_data, scene, location=(0, 0, 0.8))
    for frame, energy in ((1, 0.0), (1 + LOOP_FRAMES // 2, 300.0), (1 + LOOP_FRAMES, 0.0)):
        light_data.energy = energy
        light_data.keyframe_insert("energy", frame=frame)

    # Camera on a turntable: an empty spins 360 degrees over the loop and drags
    # camera round with it. Linear keys, so it never slows down at seam (looping point).
    prefs.keyframe_new_interpolation_type = "LINEAR"
    rig = new_object("CameraOrbit", None, scene)
    cam = new_object("Camera", bpy.data.cameras.new("Camera"), scene, location=(0, -4.0, 1.2))
    cam.parent = rig
    track = cam.constraints.new("TRACK_TO")
    track.target = seed
    scene.camera = cam
    rig.rotation_euler = (0, 0, 0)
    rig.keyframe_insert("rotation_euler", index=2, frame=1)
    rig.rotation_euler = (0, 0, 2 * math.pi)
    rig.keyframe_insert("rotation_euler", index=2, frame=1 + LOOP_FRAMES)

    prefs.keyframe_new_interpolation_type = old_interp
    scene.frame_set(1)
    return seed, mod, inputs


if __name__ == "__main__":
    build_scene()
    # make scene runs: blender -b -P scripts/ignite_starter.py -- blend/ignite.blend
    # Whatever comes after -- is the file to save the scene to.
    if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1:
        path = sys.argv[sys.argv.index("--") + 1]
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(path))
        print("Saved", path)
