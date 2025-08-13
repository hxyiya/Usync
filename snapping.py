import bpy

# Define the panel class
class SnapPanel(bpy.types.Panel):
    bl_label = "Snapping"
    bl_idname = "PT_SnapPanel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    # Draw the panel
    def draw(self, context):
        layout = self.layout

        box = layout.box()
        row = box.row()
        row.label(text="Grid Snap", icon="SNAP_GRID")
        row.operator("wm.snap_settings_change", text="Activate").setting = 'INCREMENT'
        
        row = layout.row()
        row.operator("wm.change_grid_scale", text="1.0").scale = 1.0
        row.operator("wm.change_grid_scale", text="0.5").scale = 0.5
        row.operator("wm.change_grid_scale", text="0.25").scale = 0.25
        row.operator("wm.change_grid_scale", text="0.1").scale = 0.1

        # Custom grid scale input
        row = layout.row()
        row.prop(context.scene, "custom_grid_scale", text="Custom")
        row.operator("wm.change_grid_scale_custom", text="Set").scale = context.scene.custom_grid_scale
        
        box = layout.box()
        row = box.row()
        row.label(text="Face Snap Align", icon="SNAP_FACE")
        row.operator("wm.snap_settings_change", text="Activate").setting = 'FACE'
        
        box = layout.box()
        row = box.row()
        row.label(text="Face Snap", icon="SNAP_FACE")
        row.operator("wm.snap_settings_change_custom", text="Activate").setting = 'FACE_NO_ROTATION'
        
        box = layout.box()
        row = box.row()
        row.label(text="Vertex Snap", icon="SNAP_VERTEX")
        row.operator("wm.snap_settings_vertex", text="Activate")  # New Button


# Operator to change snap settings to vertex
class SnapSettingsChangeVertexOperator(bpy.types.Operator):
    bl_idname = "wm.snap_settings_vertex"
    bl_label = "Switch to Vertex Snap"
    
    def execute(self, context):
        bpy.context.scene.tool_settings.use_snap = True
        bpy.context.scene.tool_settings.snap_elements = {'VERTEX'}
        bpy.context.scene.tool_settings.use_snap_align_rotation = False
        bpy.context.scene.tool_settings.use_snap_backface_culling = False
        bpy.context.scene.tool_settings.use_snap_rotate = True
        bpy.context.scene.tool_settings.use_snap_translate = True
        bpy.context.scene.tool_settings.use_snap_scale = False
        bpy.context.scene.tool_settings.snap_target = 'ACTIVE'

        return {'FINISHED'}


# Operator to change snap settings
class SnapSettingsChangeOperator(bpy.types.Operator):
    bl_idname = "wm.snap_settings_change"
    bl_label = "Change Snap Settings"
    
    setting: bpy.props.StringProperty()

    def execute(self, context):
        bpy.context.scene.tool_settings.use_snap = True
        
        if self.setting == 'INCREMENT':
            context.tool_settings.snap_elements = {'INCREMENT'}
            #context.scene.tool_settings.use_snap_grid_absolute = True
            context.scene.tool_settings.use_snap_translate = True
            context.scene.tool_settings.use_snap_rotate = True
            context.scene.tool_settings.snap_target = 'ACTIVE'


        elif self.setting == 'FACE':
            context.tool_settings.snap_elements = {'FACE'}
            context.scene.tool_settings.snap_target = 'MEDIAN'
            context.scene.tool_settings.use_snap_align_rotation = True
            context.scene.tool_settings.use_snap_translate = True
            context.scene.tool_settings.snap_target = 'ACTIVE'
        return {'FINISHED'}


# Operator to change snap settings with no rotation
class SnapSettingsChangeNoRotationOperator(bpy.types.Operator):
    bl_idname = "wm.snap_settings_change_custom"
    bl_label = "Change Snap Settings (No Rotation)"
    
    setting: bpy.props.StringProperty()

    def execute(self, context):
        bpy.context.scene.tool_settings.use_snap = True
        
        if self.setting == 'FACE_NO_ROTATION':
            context.tool_settings.snap_elements = {'FACE'}
            context.scene.tool_settings.snap_target = 'MEDIAN'
            context.scene.tool_settings.use_snap_align_rotation = False
            context.scene.tool_settings.use_snap_translate = True
        return {'FINISHED'}


# Operator to change grid scale
class ChangeGridScaleOperator(bpy.types.Operator):
    bl_idname = "wm.change_grid_scale"
    bl_label = "Change Grid Scale"
    
    scale: bpy.props.FloatProperty()

    def execute(self, context):
        bpy.context.space_data.overlay.grid_scale = self.scale
        return {'FINISHED'}


# Operator to change custom grid scale
class ChangeCustomGridScaleOperator(bpy.types.Operator):
    bl_idname = "wm.change_grid_scale_custom"
    bl_label = "Change Custom Grid Scale"
    
    scale: bpy.props.FloatProperty()

    def execute(self, context):
        bpy.context.space_data.overlay.grid_scale = self.scale
        return {'FINISHED'}


# Register the panel class and operators
def register():
    bpy.utils.register_class(SnapPanel)
    bpy.utils.register_class(SnapSettingsChangeOperator)
    bpy.utils.register_class(SnapSettingsChangeNoRotationOperator)
    bpy.utils.register_class(SnapSettingsChangeVertexOperator)
    bpy.utils.register_class(ChangeGridScaleOperator)
    bpy.utils.register_class(ChangeCustomGridScaleOperator)
    bpy.types.Scene.custom_grid_scale = bpy.props.FloatProperty(name="Custom Grid Scale", default=0.01)


# Unregister the panel class and operators
def unregister():
    bpy.utils.unregister_class(SnapPanel)
    bpy.utils.unregister_class(SnapSettingsChangeOperator)
    bpy.utils.unregister_class(SnapSettingsChangeNoRotationOperator)
    bpy.utils.unregister_class(SnapSettingsChangeVertexOperator)
    bpy.utils.unregister_class(ChangeGridScaleOperator)
    bpy.utils.unregister_class(ChangeCustomGridScaleOperator)
    del bpy.types.Scene.custom_grid_scale


# For testing the script in Blender's text editor
if __name__ == "__main__":
    register()
