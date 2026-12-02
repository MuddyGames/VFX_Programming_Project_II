"""
Practical 10

Step 4: Instance on Points

    Group Input (Geometry) --------------------------> Points  \
    Cube (Instance Size) ----------------------------> Instance -> Instance on Points
                                                                    -> Group Output

Instance on Points puts a copy of one thing on every point of another.
Here a small cube lands on every vertex of an icosphere.

Instances are cheap: Blender stores the one cube and a list of where to put
it, so you can have thousands of them and your PC won't break a sweat.
(Well. Mostly.)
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


def ico_object(name, radius=1.0, subdivisions=2):
    """Make an icosphere mesh object and put it in the scene.
    More subdivisions = more vertices = more cubes. Go easy."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Step 4
clear_scene()
sphere = ico_object("Step4_Sphere", radius=1.0, subdivisions=2)
group = bpy.data.node_groups.new("Step4_Instances", "GeometryNodeTree")
group.is_modifier = True

iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
size = iface.new_socket("Instance Size", in_out="INPUT", socket_type="NodeSocketFloat")
size.default_value, size.min_value, size.max_value = 0.15, 0.0, 2.0
keep = iface.new_socket("Show Sphere", in_out="INPUT", socket_type="NodeSocketBool")
keep.default_value = True
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# Modifier after the inputs, so it picks up their defaults (see Step 2)
mod = sphere.modifiers.new("GeometryNodes", "NODES")
mod.node_group = group

nodes, links = group.nodes, group.links
group_in = nodes.new("NodeGroupInput")
group_in.location = (-600, 0)

group_out = nodes.new("NodeGroupOutput")
group_out.location = (600, 0)

# 1. The thing to copy: a cube made by a node, sized by a group input
cube = nodes.new("GeometryNodeMeshCube")
cube.location = (-300, -200)
links.new(group_in.outputs["Instance Size"], cube.inputs["Size"])

# 2. Stick a copy on every point of the incoming geometry (the icosphere)
instance = nodes.new("GeometryNodeInstanceOnPoints")
instance.location = (0, 0)

links.new(group_in.outputs["Geometry"], instance.inputs["Points"])
links.new(cube.outputs["Mesh"], instance.inputs["Instance"])

# 3. Join Geometry keeps the original sphere as well as the cubes.
#    The Switch lets you hide the sphere when it's getting in the way
#    of the good stuff.
switch = nodes.new("GeometryNodeSwitch")
switch.location = (0, 250)
switch.input_type = "GEOMETRY"
links.new(group_in.outputs["Show Sphere"], switch.inputs["Switch"])
links.new(group_in.outputs["Geometry"], switch.inputs["True"])

join = nodes.new("GeometryNodeJoinGeometry")
join.location = (300, 0)

links.new(switch.outputs[0], join.inputs["Geometry"])
links.new(instance.outputs["Instances"], join.inputs["Geometry"])
links.new(join.outputs["Geometry"], group_out.inputs["Geometry"])

print(f"Step 4 done: {len(sphere.data.vertices)} cubes, one for every vertex. "
      "Not bad for a few lines of code.")
