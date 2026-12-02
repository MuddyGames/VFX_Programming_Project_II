"""
Practical 10
Step 1: Geometry Nodes setup

Group Input -> Transform Geometry -> Group Output

Three nodes. Sure its hardly a node tree at all, more of a node twig.
But every Geometry Nodes setup you ever build starts exactly like this,
so get to know it the way you know the road home. Mussel memory, you know? 
The cube is the only object in the scene, and it sits at the origin.

Cube gets a Geometry Nodes modifier, and we keyframe Transform
Geometry nodes own inputs so it moves, turns and gets squashed.
Open the Geometry Nodes workspace and press Play to see it in action.
"""

import math
import bmesh
import bpy

# Helpers (no need to touch these, they are grand as they are)
def clear_scene():
    """Clear the decks. Deletes every object and node group so you can run
    the script again without ending up with a cube on a cube on a cube."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for group in list(bpy.data.node_groups):
        bpy.data.node_groups.remove(group)


def cube_object(name, size=1.0):
    """Make a cube mesh object and put it in the scene.
    (bmesh builds the mesh directly - no clicking Add > Mesh > Cube for us.)"""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Step 1
clear_scene()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 120

cube = cube_object("Step1_Cube")

# 1. A node group is the tree you see in the Geometry Nodes editor.
#    Give it a name you will still recognise at two in the morning.
group = bpy.data.node_groups.new("Step1_Transform", "GeometryNodeTree")
group.is_modifier = True

# 2. Every modifier node group needs a Geometry in and a Geometry out.
group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# 3. Put modifier on cube and hand it the node group
mod = cube.modifiers.new("GeometryNodes", "NODES")
mod.node_group = group

# 4. Add the nodes. Locations are only for tidiness in the editor
#    Blender couldn not care less, but future self will thank you.
nodes, links = group.nodes, group.links
group_in = nodes.new("NodeGroupInput")
group_in.location = (-400, 0)

transform = nodes.new("GeometryNodeTransform")
transform.location = (0, 0)

group_out = nodes.new("NodeGroupOutput")
group_out.location = (400, 0)

# 5. Wire them up: Group Input -> Transform Geometry -> Group Output
links.new(group_in.outputs["Geometry"], transform.inputs["Geometry"])
links.new(transform.outputs["Geometry"], group_out.inputs["Geometry"])

# 6. Keyframe the Transform nodes own inputs. Same as right-clicking a
#    value and choosing Insert Keyframe, only without the clicking.
translation = transform.inputs["Translation"]
rotation = transform.inputs["Rotation"]
scale = transform.inputs["Scale"]

translation.default_value = (0, 0, 0)
rotation.default_value = (0, 0, 0)
scale.default_value = (1, 1, 1)

for socket in (translation, rotation, scale):
    socket.keyframe_insert("default_value", frame=1)

translation.default_value = (0, 0, 2)                  # up she goes, 2 m
translation.keyframe_insert("default_value", frame=40)

rotation.default_value = (0, 0, math.radians(90))      # a quarter turn on Z ... easy now
rotation.keyframe_insert("default_value", frame=80)

scale.default_value = (2, 2, 0.5)                      # flat as a Pancake Tuesday pancake
scale.keyframe_insert("default_value", frame=80)

translation.default_value = (0, 0, 0)                  # and back down to earth
translation.keyframe_insert("default_value", frame=120)

print("Step 1 done. Press Play and watch the cube go about its business, clubbing or dancing or whatever ye call it.")
