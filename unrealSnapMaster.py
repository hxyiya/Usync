import bpy
import math
from bpy.app.handlers import persistent

# Set to store tracked objects
snap_tracked_objects = set()
current_scene = None  # To keep track of the current scene

# Function to snap location
def snap_location(obj, factor):
    loc = obj.location
    loc.x = round(loc.x / factor) * factor
    loc.y = round(loc.y / factor) * factor
    loc.z = round(loc.z / factor) * factor
    obj.location = loc

# Function to snap rotation
def snap_rotation(obj, factor_degrees):
    rotation_factor = math.radians(factor_degrees)
    rot = obj.rotation_euler
    rot.x = round(rot.x / rotation_factor) * rotation_factor
    rot.y = round(rot.y / rotation_factor) * rotation_factor
    rot.z = round(rot.z / rotation_factor) * rotation_factor
    obj.rotation_euler = rot

# Function to snap scale
def snap_scale(obj, factor):
    scale = obj.scale
    scale.x = round(scale.x / factor) * factor
    scale.y = round(scale.y / factor) * factor
    scale.z = round(scale.z / factor) * factor
    obj.scale = scale

# Handler function to monitor object addition
def snap_monitor_new_objects(scene):
    global snap_tracked_objects
    # Check for new objects in the scene
    current_objects = set(bpy.context.scene.objects)
    new_objects = current_objects - snap_tracked_objects

    for obj in new_objects:
        if bpy.context.scene.snap_enabled:
            snap_location(obj, bpy.context.scene.snap_factor)
        if bpy.context.scene.snap_rotation_enabled:
            snap_rotation(obj, bpy.context.scene.snap_rotation_factor)
        if bpy.context.scene.snap_scale_enabled:
            snap_scale(obj, bpy.context.scene.snap_scale_factor)

    # Update the tracked objects
    snap_tracked_objects = current_objects

# Handler function to monitor object transformations
def snap_monitor_object_transform(scene):
    for obj in bpy.context.selected_objects:
        if bpy.context.scene.snap_enabled:
            snap_location(obj, bpy.context.scene.snap_factor)
        if bpy.context.scene.snap_rotation_enabled:
            snap_rotation(obj, bpy.context.scene.snap_rotation_factor)
        if bpy.context.scene.snap_scale_enabled:
            snap_scale(obj, bpy.context.scene.snap_scale_factor)

# UI Panel in the viewport header
class VIEW3D_PT_SnapMainPanel(bpy.types.Panel):
    #bl_context = "objectmode"
    bl_label = "Snap Master"
    bl_idname = "VIEW3D_PT_snap_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # Toggle button for enabling/disabling location snapping
        box = layout.box()
        row = box.row()
        row.prop(scene, "snap_enabled", text="Location Snap", toggle=True, icon='EMPTY_ARROWS')

        # Float input for snapping factor (location)
        layout.prop(scene, "snap_factor", text="Location Factor")

        # Toggle button for enabling/disabling rotation snapping
        box = layout.box()
        row = box.row()
        row.prop(scene, "snap_rotation_enabled", text="Rotation Snap", toggle=True, icon='ORIENTATION_GIMBAL')

        # Float input for snapping factor (rotation)
        layout.prop(scene, "snap_rotation_factor", text="Rotation Factor (Degrees)")

        # Toggle button for enabling/disabling scale snapping
        box = layout.box()
        row = box.row()
        row.prop(scene, "snap_scale_enabled", text="Scale Snap", toggle=True, icon='TRANSFORM_ORIGINS')

        # Float input for snapping factor (scale)
        layout.prop(scene, "snap_scale_factor", text="Scale Factor")

# Handler that wraps around the object monitoring functions
def snap_main_handler(scene):
    snap_monitor_new_objects(scene)
    snap_monitor_object_transform(scene)

# Handler to detect scene changes
def snap_scene_change_handler(scene):
    global current_scene
    if bpy.context.scene != current_scene:
        # Scene has changed
        current_scene = bpy.context.scene
        # Re-initialize handlers and variables
        init_snap_handler()

# Function to initialize the handler with a slight delay
def init_snap_handler():
    global snap_tracked_objects
    global current_scene
    snap_tracked_objects.clear()
    snap_tracked_objects.update(bpy.context.scene.objects)
    current_scene = bpy.context.scene
    # Ensure handlers are not added multiple times
    if snap_scene_change_handler not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(snap_scene_change_handler)
    if snap_main_handler not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(snap_main_handler)
    return None  # Stop the timer after initialization

@persistent
def on_load_post(dummy):
    init_snap_handler()

# Register and attach the handler
def register():
    bpy.utils.register_class(VIEW3D_PT_SnapMainPanel)

    # Add properties to the scene
    bpy.types.Scene.snap_enabled = bpy.props.BoolProperty(
        name="Enable Location Snap",
        description="Enable automatic snapping of object locations",
        default=False
    )
    bpy.types.Scene.snap_factor = bpy.props.FloatProperty(
        name="Location Snap Factor",
        description="Factor to use for snapping object locations",
        default=0.1
    )
    bpy.types.Scene.snap_rotation_enabled = bpy.props.BoolProperty(
        name="Enable Rotation Snap",
        description="Enable automatic snapping of object rotations",
        default=False
    )
    bpy.types.Scene.snap_rotation_factor = bpy.props.FloatProperty(
        name="Rotation Snap Factor",
        description="Factor to use for snapping object rotations (in degrees)",
        default=10.0
    )
    bpy.types.Scene.snap_scale_enabled = bpy.props.BoolProperty(
        name="Enable Scale Snap",
        description="Enable automatic snapping of object scales",
        default=False
    )
    bpy.types.Scene.snap_scale_factor = bpy.props.FloatProperty(
        name="Scale Snap Factor",
        description="Factor to use for snapping object scales",
        default=0.1
    )

    # Register the load_post handler
    if on_load_post not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(on_load_post)

    # Delay handler attachment until objects are accessible
    bpy.app.timers.register(init_snap_handler)

# Unregister and detach the handler
def unregister():
    bpy.utils.unregister_class(VIEW3D_PT_SnapMainPanel)

    del bpy.types.Scene.snap_enabled
    del bpy.types.Scene.snap_factor
    del bpy.types.Scene.snap_rotation_enabled
    del bpy.types.Scene.snap_rotation_factor
    del bpy.types.Scene.snap_scale_enabled
    del bpy.types.Scene.snap_scale_factor

    # Remove handlers if they are registered
    if snap_main_handler in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(snap_main_handler)
    if snap_scene_change_handler in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(snap_scene_change_handler)
    if on_load_post in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(on_load_post)

if __name__ == "__main__":
    register()
