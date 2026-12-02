"""
Practical 10
Step 2: Group inputs

    Group Input (Geometry, Height, Spin, Size) -> Combine XYZ / Euler to Rotation
        -> Transform Geometry -> Group Output

Group inputs are the knobs and dials on the modifier panel. Expose an input
and anyone can fiddle with your effect without ever opening the node tree.
That is what "modifiable inputs" means in the Project 02 brief....so this is
the step that earns you marks later.

Select Step2_Cube and look at the Modifier tab (blue spanner).
"""
import math

import bmesh
import bpy

# Helpers (no need to touch these, they are grand as they are)
def clear_scene():
    """Clear the decks so the script can be run again."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for group in list(bpy.data.node_groups):
        bpy.data.node_groups.remove(group)


def cube_object(name, size=1.0):
    """Make a cube mesh object and put it in the scene."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_input(mod, socket, value, frame=None):
    """Set (and optionally keyframe) a group input on the modifier.

    Blender 5.2 moved furniture around: modifier inputs now live in
    mod.properties.inputs instead of mod["Socket_2"]. This helper works on
    old and new versions."""
    ident = socket.identifier                      # e.g. "Socket_2"
    if hasattr(mod, "properties"):                 # Blender 5.2 and later
        prop = getattr(mod.properties.inputs, ident)
        prop.value = value
        if frame is not None:
            prop.keyframe_insert("value", frame=frame)
    else:                                          # Blender 4.0 - 5.1
        mod[ident] = value
        if frame is not None:
            mod.keyframe_insert(data_path=f'["{ident}"]', frame=frame)


# Step 2
clear_scene()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 120

cube = cube_object("Step2_Cube")
group = bpy.data.node_groups.new("Step2_GroupInputs", "GeometryNodeTree")
group.is_modifier = True

# 1. Group inputs: every new_socket() adds another dial to the modifier panel
iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")

height = iface.new_socket("Height", in_out="INPUT", socket_type="NodeSocketFloat")
height.default_value, height.min_value, height.max_value = 0.0, 0.0, 10.0

spin = iface.new_socket("Spin", in_out="INPUT", socket_type="NodeSocketFloat")
spin.default_value = 0.0                 # degrees - nobody thinks in radians before the first coffee

size = iface.new_socket("Size", in_out="INPUT", socket_type="NodeSocketFloat")
size.default_value, size.min_value, size.max_value = 1.0, 0.0, 10.0

iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# Add the modifier AFTER creating the inputs, so it starts with their default
# values. Do it the other way round and every input starts at 0, and you will
# lose an hour wondering why nothing moves. (Ask me how I know....go on, ask me)
mod = cube.modifiers.new("GeometryNodes", "NODES")
mod.node_group = group

# 2. Nodes
nodes, links = group.nodes, group.links

group_in = nodes.new("NodeGroupInput")
group_in.location = (-700, 0)

group_out = nodes.new("NodeGroupOutput")
group_out.location = (400, 0)

transform = nodes.new("GeometryNodeTransform")
transform.location = (100, 0)

# Height is one number, but Translation wants (x, y, z): Combine XYZ sorts that out
move = nodes.new("ShaderNodeCombineXYZ")
move.location = (-300, 100)

links.new(group_in.outputs["Height"], move.inputs["Z"])
links.new(move.outputs["Vector"], transform.inputs["Translation"])

# Spin in degrees -> radians -> a proper rotation around Z.
# Transform node wants a real rotation, not a vector. It's fussy so Euler to Rotation does the conversion.
to_radians = nodes.new("ShaderNodeMath")
to_radians.location = (-450, -100)

to_radians.operation = "RADIANS"

links.new(group_in.outputs["Spin"], to_radians.inputs[0])

turn = nodes.new("ShaderNodeCombineXYZ")
turn.location = (-300, -100)

links.new(to_radians.outputs[0], turn.inputs["Z"])

euler = nodes.new("FunctionNodeEulerToRotation")
euler.location = (-150, -100)

links.new(turn.outputs["Vector"], euler.inputs[0])
links.new(euler.outputs[0], transform.inputs["Rotation"])

# Size...a single number plugged into Scale fills x, y and z. Handy.
links.new(group_in.outputs["Size"], transform.inputs["Scale"])

links.new(group_in.outputs["Geometry"], transform.inputs["Geometry"])
links.new(transform.outputs["Geometry"], group_out.inputs["Geometry"])

# 3. Keyframe the modifier inputs (not the nodes this time)
set_input(mod, height, 0.0, frame=1)
set_input(mod, height, 2.0, frame=60)      # up...
set_input(mod, height, 0.0, frame=120)     # ...and down again
set_input(mod, spin, 0.0, frame=1)
set_input(mod, spin, 360.0, frame=120)     # one full twirl
set_input(mod, size, 1.0, frame=1)
set_input(mod, size, 0.5, frame=60)        # shrinks at the top, like a wool jumper in a hot wash
set_input(mod, size, 1.0, frame=120)

print("Step 2 done. Have a go at Height, Spin and Size on the modifier panel.")
