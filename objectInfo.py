import bpy


class OBJECT_PT_InfoOperatorPanel(bpy.types.Panel):
    bl_label = "Object Info"
    bl_idname = "OBJECT_PT_info_operator_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        obj = context.object

        # Display Transform
        box = layout.box()
        row = box.row()
        try:
            row.label(text="Object Name: " + obj.name)
        except:
            return
        row = layout.row()
        row.prop(obj, "location")
        row = layout.row()
        row.prop(obj, "rotation_euler")
        row = layout.row()
        row.prop(obj, "scale")

        #These classes are located in leveldesign
        row = layout.row()
        row.label(text="Reset Object Transform")
        row = layout.row()
        row.operator("object.reset_location_operator", text="Location")
        row.operator("object.reset_rotation_operator", text="Rotation")
        row.operator("object.reset_scale_operator", text="Scale")

        # Custom Properties (assetName and levelExport)
        box = layout.box()
        row = box.row()
        row.label(text="Custom Properties", icon='PROPERTIES')

        row = layout.row()
        asset_name = obj.get("assetName", "None")
        row.label(text=f"assetName: {asset_name}")

        row = layout.row()
        level_export = obj.get("levelExport", "None")
        row.label(text=f"levelExport: {level_export}")

        box = layout.box()
        row = box.row()
        row.operator("object.set_level_export_true", text="Export True")
        row.operator("object.set_level_export_false", text="Export False")

        box = layout.box()
        row = box.row()
        row.operator("object.set_display_operator", text="Solid").value = "TEXTURED"
        row.operator("object.set_display_operator", text="Wire").value = "WIRE"

        #Copy Transform
        box = layout.box()
        row = box.row()
        row.label(text="Copy Transform", icon='COPYDOWN')
        
        row = layout.row()
        row.operator("object.copy_transform_operator", text="Copy Transform")
        row.operator("object.paste_transform_operator", text="Paste Transform")
        row = layout.row()
        row.operator("object.paste_location_operator", text="Paste Location")
        row.operator("object.paste_rotation_operator", text="Paste Rotation")
        row.operator("object.paste_scale_operator", text="Paste Scale")

class CopyTransformOperator(bpy.types.Operator):
    bl_idname = "object.copy_transform_operator"
    bl_label = "Copy Transform"

    def execute(self, context):
        selected_object = context.active_object

        # Save the transform of the selected object
        bpy.context.scene["copied_transform"] = selected_object.location.copy(), selected_object.rotation_euler.copy(), selected_object.scale.copy()

        self.report({'INFO'}, "Transform copied successfully!")
        return {'FINISHED'}
    
class PasteTransformOperator(bpy.types.Operator):
    bl_idname = "object.paste_transform_operator"
    bl_label = "Paste Transform"

    def execute(self, context):
        selected_objects = context.selected_objects

        if "copied_transform" in bpy.context.scene:
            copied_transform = bpy.context.scene["copied_transform"]
            location, rotation_euler, scale = copied_transform

            for obj in selected_objects:
                obj.location = location
                obj.rotation_euler = rotation_euler
                obj.scale = scale

            self.report({'INFO'}, "Transform pasted successfully on all selected objects!")
        else:
            self.report({'ERROR'}, "No transform has been copied!")

        return {'FINISHED'}
    
class PasteLocationOperator(bpy.types.Operator):
    bl_idname = "object.paste_location_operator"
    bl_label = "Paste Location"

    def execute(self, context):
        selected_objects = context.selected_objects

        if "copied_transform" in bpy.context.scene:
            copied_transform = bpy.context.scene["copied_transform"]
            location, _, _ = copied_transform

            for obj in selected_objects:
                obj.location = location

            self.report({'INFO'}, "Location pasted successfully on all selected objects!")
        else:
            self.report({'ERROR'}, "No transform has been copied!")

        return {'FINISHED'}

class PasteRotationOperator(bpy.types.Operator):
    bl_idname = "object.paste_rotation_operator"
    bl_label = "Paste Rotation"

    def execute(self, context):
        selected_objects = context.selected_objects

        if "copied_transform" in bpy.context.scene:
            copied_transform = bpy.context.scene["copied_transform"]
            _, rotation_euler, _ = copied_transform

            for obj in selected_objects:
                obj.rotation_euler = rotation_euler

            self.report({'INFO'}, "Rotation pasted successfully on all selected objects!")
        else:
            self.report({'ERROR'}, "No transform has been copied!")

        return {'FINISHED'}
    
class PasteScaleOperator(bpy.types.Operator):
    bl_idname = "object.paste_scale_operator"
    bl_label = "Paste Scale"

    def execute(self, context):
        selected_objects = context.selected_objects

        if "copied_transform" in bpy.context.scene:
            copied_transform = bpy.context.scene["copied_transform"]
            _, _, scale = copied_transform

            for obj in selected_objects:
                obj.scale = scale

            self.report({'INFO'}, "Scale pasted successfully on all selected objects!")
        else:
            self.report({'ERROR'}, "No transform has been copied!")

        return {'FINISHED'}

class SetDisplayOperator(bpy.types.Operator):
    bl_idname = "object.set_display_operator"
    bl_label = "Set Display Operator"

    value: bpy.props.StringProperty()

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            if self.value == "TEXTURED":
                obj.display_type = 'TEXTURED'
            elif self.value == "WIRE":
                obj.display_type = 'WIRE'

        self.report({'INFO'}, "Display set to " + self.value)
        return {'FINISHED'}
    
class SetDisplayOperator(bpy.types.Operator):
    bl_idname = "object.set_display_operator"
    bl_label = "Set Display Operator"

    value: bpy.props.StringProperty()

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            if self.value == "TEXTURED":
                obj.display_type = 'TEXTURED'
            elif self.value == "WIRE":
                obj.display_type = 'WIRE'

        self.report({'INFO'}, "Display set to " + self.value)
        return {'FINISHED'}

def register():
    bpy.utils.register_class(OBJECT_PT_InfoOperatorPanel)
    bpy.utils.register_class(CopyTransformOperator)
    bpy.utils.register_class(PasteTransformOperator)
    bpy.utils.register_class(PasteLocationOperator)
    bpy.utils.register_class(PasteRotationOperator)
    bpy.utils.register_class(PasteScaleOperator)
    bpy.utils.register_class(SetDisplayOperator)


def unregister():
    bpy.utils.unregister_class(OBJECT_PT_InfoOperatorPanel)
    bpy.utils.unregister_class(CopyTransformOperator)
    bpy.utils.unregister_class(PasteTransformOperator)
    bpy.utils.unregister_class(PasteLocationOperator)
    bpy.utils.unregister_class(PasteRotationOperator)
    bpy.utils.unregister_class(PasteScaleOperator)
    bpy.utils.unregister_class(SetDisplayOperator)


if __name__ == "__main__":
    register()
