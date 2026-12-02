"""
Practical 10

Step 5: Distribute Points on Faces + random values

    Group Input (Geometry) -> Distribute Points on Faces (Density, Seed)
        Points   -> Instance on Points (Points)
        Rotation -> Instance on Points (Rotation)     spikes point outwards
    Cone -> Instance on Points (Instance)
    Random Value (Min Length, Max Length) -> Combine XYZ -> Scale
    -> Join Geometry (+ the original sphere) -> Group Output

Step 4 used the vertices. Distribute Points on Faces ignores them and
scatters as many points as you like across the surface, like hundreds and
thousands on a fairy cake.

The Random Value node is a "field": one node, a different answer for every
point. Like asking the whole class what time the lab starts.

This spiky ball is what the Ignite effect (Step 6) is built from.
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
    """Make an icosphere mesh object and put it in the scene."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def new_input(iface, name, kind, default, low=None, high=None):
    """Add a group input (a dial on the modifier panel) in one line
    instead of three. Laziness is a virtue in programming."""
    socket = iface.new_socket(name, in_out="INPUT", socket_type=kind)
    socket.default_value = default
    if low is not None:
        socket.min_value, socket.max_value = low, high
    return socket


# Step 5
clear_scene()
sphere = ico_object("Step5_Sphere", radius=0.5, subdivisions=3)
group = bpy.data.node_groups.new("Step5_Distribute", "GeometryNodeTree")
group.is_modifier = True

iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
new_input(iface, "Density", "NodeSocketFloat", 60.0, 0.0, 1000.0)    # points per square metre
new_input(iface, "Seed", "NodeSocketInt", 0, 0, 10000)               # a different shuffle
new_input(iface, "Min Length", "NodeSocketFloat", 0.2, 0.0, 5.0)
new_input(iface, "Max Length", "NodeSocketFloat", 0.8, 0.0, 5.0)
new_input(iface, "Width", "NodeSocketFloat", 0.05, 0.0, 1.0)
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# Modifier after the inputs, so it picks up their defaults (see Step 2)
mod = sphere.modifiers.new("GeometryNodes", "NODES")
mod.node_group = group

nodes, links = group.nodes, group.links
group_in = nodes.new("NodeGroupInput")
group_in.location = (-800, 0)

group_out = nodes.new("NodeGroupOutput")
group_out.location = (700, 0)

# 1. Scatter points all over the surface
scatter = nodes.new("GeometryNodeDistributePointsOnFaces")
scatter.location = (-450, 200)

links.new(group_in.outputs["Geometry"], scatter.inputs["Mesh"])
links.new(group_in.outputs["Density"], scatter.inputs["Density"])
links.new(group_in.outputs["Seed"], scatter.inputs["Seed"])

# 2. The spike: a cone, pointy at the top, 1 m tall
#    (we cut it down to size with Scale below)
cone = nodes.new("GeometryNodeMeshCone") 
cone.location = (-450, -100)
cone.inputs["Radius Top"].default_value = 0.0
cone.inputs["Radius Bottom"].default_value = 1.0
cone.inputs["Depth"].default_value = 1.0

# 3. A different random length for every spike
random = nodes.new("FunctionNodeRandomValue")
random.location = (-450, -400)

random.data_type = "FLOAT"
links.new(group_in.outputs["Min Length"], random.inputs["Min"])
links.new(group_in.outputs["Max Length"], random.inputs["Max"])
links.new(group_in.outputs["Seed"], random.inputs["Seed"])

# Scale (x, y, z) = (Width, Width, random length): thin and tall, every one different
scale = nodes.new("ShaderNodeCombineXYZ")
scale.location = (-150, -300)

links.new(group_in.outputs["Width"], scale.inputs["X"])
links.new(group_in.outputs["Width"], scale.inputs["Y"])
links.new(random.outputs["Value"], scale.inputs["Z"])

# 4. Instance the cones on the points. The Rotation output from Distribute
#    points each spike away from the surface - leave it out and they all
#    point straight up like a crowd at a match when someone scores.
instance = nodes.new("GeometryNodeInstanceOnPoints")
instance.location = (150, 100)

links.new(scatter.outputs["Points"], instance.inputs["Points"])
links.new(cone.outputs["Mesh"], instance.inputs["Instance"])
links.new(scatter.outputs["Rotation"], instance.inputs["Rotation"])
links.new(scale.outputs["Vector"], instance.inputs["Scale"])

# 5. Keep the sphere and add the spikes
join = nodes.new("GeometryNodeJoinGeometry")
join.location = (450, 0)

links.new(group_in.outputs["Geometry"], join.inputs["Geometry"])
links.new(instance.outputs["Instances"], join.inputs["Geometry"])
links.new(join.outputs["Geometry"], group_out.inputs["Geometry"])

print("Step 5 done. That's a fierce spiky ball. Hold onto it - "
      "Step 6 sets it on fire (procedurally, relax).")
