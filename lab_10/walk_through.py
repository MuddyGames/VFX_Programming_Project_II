# Add a plane to attach Geometry Nodes
import bpy

bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
plane = bpy.context.active_object

# Create a Geometry Nodes node group (the modifier does not make one for you)
node_group = bpy.data.node_groups.new("GeometryNodes", "GeometryNodeTree")
node_group.is_modifier = True
node_group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
node_group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# Add the Group Input and Group Output nodes and connect them
group_input = node_group.nodes.new("NodeGroupInput")
group_output = node_group.nodes.new("NodeGroupOutput")
node_group.links.new(group_input.outputs["Geometry"], group_output.inputs["Geometry"])

# Add the Geometry Nodes modifier to the plane
geo_nodes = plane.modifiers.new("GeometryNodes", "NODES")
geo_nodes.node_group = node_group

# Create group inputs (they appear on the modifier panel)
grid_size = node_group.interface.new_socket("Grid Size", in_out="INPUT", socket_type="NodeSocketFloat")
grid_size.default_value = 5.0
getattr(geo_nodes.properties.inputs, grid_size.identifier).value = 5.0

# Use the inputs: Grid Size -> a Grid node, Scale -> Transform Geometry
grid = node_group.nodes.new("GeometryNodeMeshGrid")
transform = node_group.nodes.new("GeometryNodeTransform")

node_group.links.new(group_input.outputs["Grid Size"], grid.inputs["Size X"])
node_group.links.new(group_input.outputs["Grid Size"], grid.inputs["Size Y"])

node_group.links.new(grid.outputs["Mesh"], transform.inputs["Geometry"])
node_group.links.new(transform.outputs["Geometry"], group_output.inputs["Geometry"])

# Animate the inputs: frames 1 to 100
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 100

grid_size_input = getattr(geo_nodes.properties.inputs, grid_size.identifier)

# Frame 1: small grid, normal scale
grid_size_input.value = 1.0
grid_size_input.keyframe_insert("value", frame=1)

# Frame 50: big grid, half scale
grid_size_input.value = 5.0
grid_size_input.keyframe_insert("value", frame=50)


# Frame 100: same as frame 1, so the animation loops smoothly
grid_size_input.value = 1.0
grid_size_input.keyframe_insert("value", frame=100)

# Camera on a turntable: an empty spins once every 100 frames and carries the camera round
bpy.ops.object.empty_add(location=(0, 0, 0))
orbit = bpy.context.active_object

bpy.ops.object.camera_add(location=(0, -10, 5))
camera = bpy.context.active_object
camera.parent = orbit
camera.constraints.new("TRACK_TO").target = plane    # always look at the plane
bpy.context.scene.camera = camera

# Driver instead of keyframes: turns at a steady speed and loops perfectly
spin = orbit.driver_add("rotation_euler", 2).driver
spin.expression = "(frame - 1) / 100 * 2 * pi"