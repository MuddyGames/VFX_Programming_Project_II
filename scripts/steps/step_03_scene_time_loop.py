"""
Practical 10

Step 3: Animation without keyframes (and a perfect loop)

    Scene Time -> Math (angle) -> Sine -> Height bob ----\
                               -> Spin ----------------- -> Transform Geometry

No keyframes at all this time. The node tree reads the current frame from
the Scene Time node and does the maths itself. Set it and forget it.

Turn the frame into an angle that goes once round a circle (0 -> 2*pi)
every Loop Frames frames, and you end up exactly where you started - like
every conversation about where to go for dinner. That's how you get a
seamless loop for Project 02.

    angle = 2 * pi * (frame - 1) / Loop Frames
"""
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


def math_node(nodes, operation, x, y, value=None):
    """Add a Math node. If value is given it fills the second input.
    You'll be adding a lot of these, so it saves a fair bit of typing."""
    node = nodes.new("ShaderNodeMath")
    node.operation = operation
    node.location = (x, y)
    if value is not None:
        node.inputs[1].default_value = value
    return node


# Step 3
LOOP_FRAMES = 120
clear_scene()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, LOOP_FRAMES

cube = cube_object("Step3_Cube")
group = bpy.data.node_groups.new("Step3_SceneTime", "GeometryNodeTree")
group.is_modifier = True

iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
bob = iface.new_socket("Bob Height", in_out="INPUT", socket_type="NodeSocketFloat")
bob.default_value = 1.0
loop = iface.new_socket("Loop Frames", in_out="INPUT", socket_type="NodeSocketInt")
loop.default_value, loop.min_value = LOOP_FRAMES, 1
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# Modifier after the inputs, so it picks up their defaults (see Step 2)
mod = cube.modifiers.new("GeometryNodes", "NODES")
mod.node_group = group

nodes, links = group.nodes, group.links
group_in = nodes.new("NodeGroupInput")
group_in.location = (-900, 0)

group_out = nodes.new("NodeGroupOutput")
group_out.location = (500, 0)

transform = nodes.new("GeometryNodeTransform")
transform.location = (250, 0)

links.new(group_in.outputs["Geometry"], transform.inputs["Geometry"])
links.new(transform.outputs["Geometry"], group_out.inputs["Geometry"])

# 1. angle = 2 * pi * (frame - 1) / Loop Frames
#    (minus 1 because Blender starts counting at frame 1, not 0 - don't ask)
time = nodes.new("GeometryNodeInputSceneTime")
time.location = (-900, -250)

minus_one = math_node(nodes, "SUBTRACT", -700, -250, 1.0)
per_loop = math_node(nodes, "DIVIDE", -550, -250)
angle = math_node(nodes, "MULTIPLY", -400, -250, 6.283185)   # 2 * pi, give or take
links.new(time.outputs["Frame"], minus_one.inputs[0])
links.new(minus_one.outputs[0], per_loop.inputs[0])
links.new(group_in.outputs["Loop Frames"], per_loop.inputs[1])
links.new(per_loop.outputs[0], angle.inputs[0])

# 2. Bob up and down: height = sin(angle) * Bob Height
#    Sine goes up, comes down and goes back up again - like Irish weather,
#    only more predictable.
sine = math_node(nodes, "SINE", -250, 0)
links.new(angle.outputs[0], sine.inputs[0])
amount = math_node(nodes, "MULTIPLY", -100, 0)
links.new(sine.outputs[0], amount.inputs[0])
links.new(group_in.outputs["Bob Height"], amount.inputs[1])
move = nodes.new("ShaderNodeCombineXYZ")
move.location = (50, 0)

links.new(amount.outputs[0], move.inputs["Z"])
links.new(move.outputs["Vector"], transform.inputs["Translation"])

# 3. Spin once per loop: rotation Z = angle (already in radians, no converting)
turn = nodes.new("ShaderNodeCombineXYZ")
turn.location = (-250, -250)

links.new(angle.outputs[0], turn.inputs["Z"])
euler = nodes.new("FunctionNodeEulerToRotation")
euler.location = (50, -250)

links.new(turn.outputs["Vector"], euler.inputs[0])
links.new(euler.outputs[0], transform.inputs["Rotation"])

print(f"Step 3 done. No keyframes, and frame {LOOP_FRAMES + 1} is the spit of frame 1.")
