import bpy
import mathutils
import math
import random

class MoveObjectOperator(bpy.types.Operator):
    bl_idname = "object.move_to_cursor"
    bl_label = "Move Object to Cursor"

    def execute(self, context):
        cursor_location = bpy.context.scene.cursor.location

        for obj in bpy.context.selected_objects:
            obj.location = cursor_location

        return {'FINISHED'}


class DuplicateAndMoveOperator(bpy.types.Operator):
    bl_idname = "object.duplicate_and_move_to_cursor"
    bl_label = "Instance and Move to Cursor"

    def execute(self, context):
        cursor_location = bpy.context.scene.cursor.location

        for obj in bpy.context.selected_objects:
            obj.select_set(False)  # Deselect the original object

            obj_instance = obj.copy()
            bpy.context.collection.objects.link(obj_instance)
            obj_instance.location = cursor_location
            obj_instance.select_set(True)  # Select the instanced object

        return {'FINISHED'}


class OBJECT_PT_MoveOperatorPanel(bpy.types.Panel):
    bl_label = "Level Design"
    bl_idname = "OBJECT_PT_move_operator_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        obj = context.object

        # Global Show/Hide Checkbox
        layout.prop(scene, "show_all_sections", text="Edit Visible")

        # Move Object
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_move_section", text="")
            row.label(text="Move Object on Axis", icon='EMPTY_ARROWS')
        elif scene.show_move_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Move Object on Axis", icon='EMPTY_ARROWS')
            

        if scene.show_move_section:
            row = layout.row()
            row.prop(scene, "move_value", text="Value")
            row = layout.row()
            row.prop(scene, "movement_type", text="Transform")
            row = layout.row()
            row.operator("object.move_operator", text="+ X").operation = "ADD_X"
            row.operator("object.move_operator", text="- X").operation = "SUBTRACT_X"
            row = layout.row()
            row.operator("object.move_operator", text="+ Y").operation = "ADD_Y"
            row.operator("object.move_operator", text="- Y").operation = "SUBTRACT_Y"
            row = layout.row()
            row.operator("object.move_operator", text="+ Z").operation = "ADD_Z"
            row.operator("object.move_operator", text="- Z").operation = "SUBTRACT_Z"
            row = layout.row()
            row.operator("object.reset_location_operator", text="Reset Location")

        # Rotate Object
        #if scene.show_all_sections and not scene.show_rotate_section:
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_rotate_section", text="")
            row.label(text="Rotate Object on Axis", icon='ORIENTATION_GIMBAL')
        elif scene.show_rotate_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Rotate Object on Axis", icon='ORIENTATION_GIMBAL')

        if scene.show_rotate_section:
                row = layout.row()
                row.prop(scene, "rotate_value_degrees", text="Value (Degrees)")
                row = layout.row()
                row.prop(scene, "rotation_increment_type", text="Transform")
                row = layout.row()
                row.operator("object.rotate_operator", text="+X").operation = "X"
                row.operator("object.rotate_operator", text="-X").operation = "-X"
                row = layout.row()
                row.operator("object.rotate_operator", text="+Y").operation = "Y"
                row.operator("object.rotate_operator", text="-Y").operation = "-Y"
                row = layout.row()
                row.operator("object.rotate_operator", text="+Z").operation = "Z"
                row.operator("object.rotate_operator", text="-Z").operation = "-Z"
                row = layout.row()
                row.operator("object.reset_rotation_operator", text="Reset Rotation")

        # Scale Object
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_scale_section", text="")
            row.label(text="Scale Object on Axis", icon='TRANSFORM_ORIGINS')
        elif scene.show_scale_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Scale Object on Axis", icon='TRANSFORM_ORIGINS')
            
        if scene.show_scale_section:
            row = layout.row()
            row.prop(scene, "scale_value", text="Value")
            row = layout.row()
            row.operator("object.scale_operator", text="+ X").operation = "ADD_X"
            row.operator("object.scale_operator", text="- X").operation = "SUBTRACT_X"
            row = layout.row()
            row.operator("object.scale_operator", text="+ Y").operation = "ADD_Y"
            row.operator("object.scale_operator", text="- Y").operation = "SUBTRACT_Y"
            row = layout.row()
            row.operator("object.scale_operator", text="+ Z").operation = "ADD_Z"
            row.operator("object.scale_operator", text="- Z").operation = "SUBTRACT_Z"
            row = layout.row()
            row.operator("object.reset_scale_operator", text="Reset Scale")

        # Mirror
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_mirror_section", text="")
            row.label(text="Mirror", icon='MOD_MIRROR')
        elif scene.show_mirror_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Mirror", icon='MOD_MIRROR')        

        if scene.show_mirror_section:
            row = layout.row()
            row.prop(scene, "duplicate_objects", text="Instance Objects")
            row = layout.row()
            row.operator("object.mirror_location_x_rotate", text="Mirror Location X and Rotate")
            row = layout.row()
            row.operator("object.mirror_location_y_rotate", text="Mirror Location Y and Rotate")
            row = layout.row()
            row.operator("object.mirror_location_x", text="Mirror Location X")
            row.operator("object.mirror_location_y", text="Mirror Location Y")

        # Random Rotation

        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_random_rotation_section", text="")
            row.label(text="Random Rotation", icon='OUTLINER_DATA_POINTCLOUD')
            
        elif scene.show_random_rotation_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Random Rotation", icon='OUTLINER_DATA_POINTCLOUD')

        if scene.show_random_rotation_section:
            layout.operator("object.random_rotation_all", text="Random Rotation")
            row = layout.row()
            row.operator("object.random_rotation_x", text="Random X")
            row.operator("object.random_rotation_y", text="Random Y")
            row.operator("object.random_rotation_z", text="Random Z")

        # Move To
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_move_to_section", text="")
            row.label(text="Move to", icon='AUTO')
            
        elif scene.show_move_to_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Move to", icon='AUTO')

        if scene.show_move_to_section:
            layout.operator("object.move_to_cursor", text="Move to Cursor")
            layout.operator("object.duplicate_and_move_to_cursor", text="Instance and Move to Cursor")

        # Round Up
        if scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.prop(scene, "show_roundup_section", text="")
            row.label(text="Round Up Loc, Rot, Scale", icon='DOT')
            
        elif scene.show_roundup_section and not scene.show_all_sections:
            box = layout.box()
            row = box.row()
            row.label(text="Round Up Loc, Rot, Scale", icon='DOT')

        if scene.show_roundup_section:
            # Location Rounding Section
            layout.label(text="Round Up Location")
            row = layout.row(align=True)
            row.operator("object.round_location", text="0.1").factor = 0.1
            row.operator("object.round_location", text="0.25").factor = 0.25
            row.operator("object.round_location", text="1.0").factor = 1.0

            # Rotation Rounding Section
            layout.label(text="Round Up Rotation")
            row = layout.row(align=True)
            row.operator("object.round_rotation", text="10°").degrees = 10
            row.operator("object.round_rotation", text="15°").degrees = 15
            row.operator("object.round_rotation", text="30°").degrees = 30
            row = layout.row(align=True)
            row.operator("object.round_rotation", text="45°").degrees = 45
            row.operator("object.round_rotation", text="90°").degrees = 90

            # Scale Rounding Section
            layout.label(text="Round Up Scale")
            row = layout.row(align=True)
            row.operator("object.round_scale", text="0.1").factor = 0.1
            row.operator("object.round_scale", text="0.25").factor = 0.25
            row.operator("object.round_scale", text="1.0").factor = 1.0


class OBJECT_OT_MoveOperator(bpy.types.Operator):
    bl_label = "Move Operator"
    bl_idname = "object.move_operator"

    operation: bpy.props.StringProperty()

    def execute(self, context):
        scene = context.scene
        move_value = scene.move_value
        movement_type = scene.movement_type

        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            if movement_type == "GLOBAL":
                if self.operation == "ADD_X":
                    obj.location.x += move_value
                elif self.operation == "SUBTRACT_X":
                    obj.location.x -= move_value
                elif self.operation == "ADD_Y":
                    obj.location.y += move_value
                elif self.operation == "SUBTRACT_Y":
                    obj.location.y -= move_value
                elif self.operation == "ADD_Z":
                    obj.location.z += move_value
                elif self.operation == "SUBTRACT_Z":
                    obj.location.z -= move_value
            elif movement_type == "LOCAL":
                local_move_vector = mathutils.Vector((0.0, 0.0, 0.0))
                if self.operation == "ADD_X":
                    local_move_vector.x += move_value
                elif self.operation == "SUBTRACT_X":
                    local_move_vector.x -= move_value
                elif self.operation == "ADD_Y":
                    local_move_vector.y += move_value
                elif self.operation == "SUBTRACT_Y":
                    local_move_vector.y -= move_value
                elif self.operation == "ADD_Z":
                    local_move_vector.z += move_value
                elif self.operation == "SUBTRACT_Z":
                    local_move_vector.z -= move_value

                # Apply local movement
                local_move_vector.rotate(obj.rotation_euler)
                obj.location += local_move_vector

        return {'FINISHED'}


class OBJECT_OT_RotateOperator(bpy.types.Operator):
    bl_label = "Rotate Operator"
    bl_idname = "object.rotate_operator"

    operation: bpy.props.StringProperty()

    def execute(self, context):
        scene = context.scene
        rotate_value_degrees = scene.rotate_value_degrees
        rotate_value_radians = math.radians(rotate_value_degrees)
        increment_type = scene.rotation_increment_type

        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            if self.operation == "X":
                if increment_type == "global":
                    obj.rotation_euler.x += rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("X", rotate_value_radians)
            elif self.operation == "-X":
                if increment_type == "global":
                    obj.rotation_euler.x -= rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("X", -rotate_value_radians)
            elif self.operation == "Y":
                if increment_type == "global":
                    obj.rotation_euler.y += rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("Y", rotate_value_radians)
            elif self.operation == "-Y":
                if increment_type == "global":
                    obj.rotation_euler.y -= rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("Y", -rotate_value_radians)
            elif self.operation == "Z":
                if increment_type == "global":
                    obj.rotation_euler.z += rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("Z", rotate_value_radians)
            elif self.operation == "-Z":
                if increment_type == "global":
                    obj.rotation_euler.z -= rotate_value_radians
                elif increment_type == "local":
                    obj.rotation_euler.rotate_axis("Z", -rotate_value_radians)

        return {'FINISHED'}


class OBJECT_OT_ResetLocationOperator(bpy.types.Operator):
    bl_label = "Reset Location Operator"
    bl_idname = "object.reset_location_operator"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            obj.location = (0, 0, 0)

        return {'FINISHED'}
    
class OBJECT_OT_ResetRotationOperator(bpy.types.Operator):
    bl_label = "Reset Rotation Operator"
    bl_idname = "object.reset_rotation_operator"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            obj.rotation_euler = (0, 0, 0)

        return {'FINISHED'}
    
class OBJECT_OT_ScaleOperator(bpy.types.Operator):
    bl_label = "Scale Operator"
    bl_idname = "object.scale_operator"

    operation: bpy.props.StringProperty()

    def execute(self, context):
        scene = context.scene
        scale_value = scene.scale_value

        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            if self.operation == "ADD_X":
                obj.scale.x += scale_value
            elif self.operation == "SUBTRACT_X":
                obj.scale.x -= scale_value
            elif self.operation == "ADD_Y":
                obj.scale.y += scale_value
            elif self.operation == "SUBTRACT_Y":
                obj.scale.y -= scale_value
            elif self.operation == "ADD_Z":
                obj.scale.z += scale_value
            elif self.operation == "SUBTRACT_Z":
                obj.scale.z -= scale_value

        return {'FINISHED'}
    
class OBJECT_OT_ResetScaleOperator(bpy.types.Operator):
    bl_label = "Reset Scale Operator"
    bl_idname = "object.reset_scale_operator"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            obj.scale = (1, 1, 1)

        return {'FINISHED'}
    
    
class OBJECT_OT_RoundLocation(bpy.types.Operator):
    bl_idname = "object.round_location"
    bl_label = "Round Location"
    
    factor: bpy.props.FloatProperty()
    
    def execute(self, context):
        selected_objects = context.selected_objects
        
        for obj in selected_objects:
            if obj.type == 'MESH':  # Ensure we're only rounding locations of mesh objects
                loc = obj.location
                loc.x = round(loc.x / self.factor) * self.factor
                loc.y = round(loc.y / self.factor) * self.factor
                loc.z = round(loc.z / self.factor) * self.factor
                obj.location = loc
                
        return {'FINISHED'}


class OBJECT_OT_RoundRotation(bpy.types.Operator):
    bl_idname = "object.round_rotation"
    bl_label = "Round Rotation"
    
    degrees: bpy.props.FloatProperty()

    def execute(self, context):
        selected_objects = context.selected_objects
        radians = math.radians(self.degrees)
        
        for obj in selected_objects:
            if obj.type == 'MESH':  # Ensure we're only rounding rotations of mesh objects
                obj.rotation_euler.x = round(obj.rotation_euler.x / radians) * radians
                obj.rotation_euler.y = round(obj.rotation_euler.y / radians) * radians
                obj.rotation_euler.z = round(obj.rotation_euler.z / radians) * radians
                
        return {'FINISHED'}


class OBJECT_OT_RoundScale(bpy.types.Operator):
    bl_idname = "object.round_scale"
    bl_label = "Round Scale"
    
    factor: bpy.props.FloatProperty()

    def execute(self, context):
        selected_objects = context.selected_objects
        
        for obj in selected_objects:
            if obj.type == 'MESH':  # Ensure we're only rounding scales of mesh objects
                scale = obj.scale
                scale.x = round(scale.x / self.factor) * self.factor
                scale.y = round(scale.y / self.factor) * self.factor
                scale.z = round(scale.z / self.factor) * self.factor
                obj.scale = scale
                
        return {'FINISHED'}
    
class SetPropertyOperator(bpy.types.Operator):
    bl_idname = "object.set_property_operator"
    bl_label = "Set Property Operator"

    value: bpy.props.BoolProperty()  # Keep BoolProperty for compatibility

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            if isinstance(self.value, bool):
                obj["levelExport"] = int(self.value)  # Convert to integer if it's a boolean
            else:
                obj["levelExport"] = self.value  # Use as is if it's an integer

        self.report({'INFO'}, "'levelExport' set to " + str(self.value))
        return {'FINISHED'}

    
# Define the operator class for X-axis rotation
class OBJECT_OT_RandomRotationX(bpy.types.Operator):
    bl_label = "Random X Rotation"
    bl_idname = "object.random_rotation_x"

    def execute(self, context):
        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Randomly rotate each selected object on the X-axis
        for obj in selected_objects:
            obj.rotation_euler[0] = random.uniform(0, 2 * 3.14159)

        return {'FINISHED'}

# Define the operator class for Y-axis rotation
class OBJECT_OT_RandomRotationY(bpy.types.Operator):
    bl_label = "Random Y Rotation"
    bl_idname = "object.random_rotation_y"

    def execute(self, context):
        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Randomly rotate each selected object on the Y-axis
        for obj in selected_objects:
            obj.rotation_euler[1] = random.uniform(0, 2 * 3.14159)

        return {'FINISHED'}

# Define the operator class for Z-axis rotation
class OBJECT_OT_RandomRotationZ(bpy.types.Operator):
    bl_label = "Random Z Rotation"
    bl_idname = "object.random_rotation_z"

    def execute(self, context):
        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Randomly rotate each selected object on the Z-axis
        for obj in selected_objects:
            obj.rotation_euler[2] = random.uniform(0, 2 * 3.14159)

        return {'FINISHED'}

# Define the operator class for random rotation on all axes
class OBJECT_OT_RandomRotationAll(bpy.types.Operator):
    bl_label = "Random Rotation (All Axes)"
    bl_idname = "object.random_rotation_all"

    def execute(self, context):
        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Randomly rotate each selected object on all axes
        for obj in selected_objects:
            obj.rotation_euler[0] = random.uniform(0, 2 * 3.14159)
            obj.rotation_euler[1] = random.uniform(0, 2 * 3.14159)
            obj.rotation_euler[2] = random.uniform(0, 2 * 3.14159)

        return {'FINISHED'}
    
class OBJECT_OT_MirrorLocationXRotate(bpy.types.Operator):
    bl_idname = "object.mirror_location_x_rotate"
    bl_label = "Mirror Location X and Rotate"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        duplicate_objects = bpy.context.scene.duplicate_objects

        for obj in selected_objects:
            if duplicate_objects:
                new_obj = obj.copy()
                bpy.context.collection.objects.link(new_obj)
                new_obj.location.x *= -1
                new_obj.rotation_euler.z += 3.14159  # Rotate 180 degrees on Z-axis
                obj.select_set(False)  # Deselect the original object
            else:
                obj.location.x *= -1
                obj.rotation_euler.z += 3.14159  # Rotate 180 degrees on Z-axis

        return {'FINISHED'}


class OBJECT_OT_MirrorLocationYRotate(bpy.types.Operator):
    bl_idname = "object.mirror_location_y_rotate"
    bl_label = "Mirror Location Y and Rotate"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        duplicate_objects = bpy.context.scene.duplicate_objects

        for obj in selected_objects:
            if duplicate_objects:
                new_obj = obj.copy()
                bpy.context.collection.objects.link(new_obj)
                new_obj.location.y *= -1
                new_obj.rotation_euler.z += 3.14159  # Rotate 180 degrees on Z-axis
                obj.select_set(False)  # Deselect the original object
            else:
                obj.location.y *= -1
                obj.rotation_euler.z += 3.14159  # Rotate 180 degrees on Z-axis

        return {'FINISHED'}


class OBJECT_OT_MirrorLocationX(bpy.types.Operator):
    bl_idname = "object.mirror_location_x"
    bl_label = "Mirror Location X"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        duplicate_objects = bpy.context.scene.duplicate_objects

        for obj in selected_objects:
            if duplicate_objects:
                new_obj = obj.copy()
                bpy.context.collection.objects.link(new_obj)
                new_obj.location.x *= -1
                obj.select_set(False)  # Deselect the original object
            else:
                obj.location.x *= -1

        return {'FINISHED'}


class OBJECT_OT_MirrorLocationY(bpy.types.Operator):
    bl_idname = "object.mirror_location_y"
    bl_label = "Mirror Location Y"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        duplicate_objects = bpy.context.scene.duplicate_objects

        for obj in selected_objects:
            if duplicate_objects:
                new_obj = obj.copy()
                bpy.context.collection.objects.link(new_obj)
                new_obj.location.y *= -1
                obj.select_set(False)  # Deselect the original object
            else:
                obj.location.y *= -1

        return {'FINISHED'}


classes = (
    OBJECT_OT_MirrorLocationXRotate,
    OBJECT_OT_MirrorLocationYRotate,
    OBJECT_OT_MirrorLocationX,
    OBJECT_OT_MirrorLocationY
)

def register():
    bpy.types.Scene.move_value = bpy.props.FloatProperty(
        name="Move Value",
        default=1.0
    )
    bpy.types.Scene.movement_type = bpy.props.EnumProperty(
        name="Movement Type",
        items=[
            ("GLOBAL", "Global", "Move objects on global axes"),
            ("LOCAL", "Local", "Move objects on local axes"),
        ],
        default="GLOBAL"
    )
    bpy.types.Scene.show_all_sections = bpy.props.BoolProperty(
        name="Show All Sections",
        default=False,
        description="Toggle to show or hide all sections"
    )
    bpy.utils.register_class(OBJECT_PT_MoveOperatorPanel)
    bpy.utils.register_class(OBJECT_OT_MoveOperator)
    bpy.utils.register_class(OBJECT_OT_ResetLocationOperator)
    
    bpy.types.Scene.rotate_value_degrees = bpy.props.FloatProperty(
        name="Rotate Value",
        default=45.0,
        min=-360.0,
        max=360.0,
        step=10,
        precision=3
    )
    bpy.types.Scene.rotation_increment_type = bpy.props.EnumProperty(
        name="Increment Type",
        items=[
            ('global', "Global", "Apply rotation increment globally"),
            ('local', "Local", "Apply rotation increment locally")
        ],
        default='global'
    )
 
    bpy.utils.register_class(OBJECT_OT_RotateOperator)
    bpy.utils.register_class(OBJECT_OT_ResetRotationOperator)
    
    bpy.types.Scene.scale_value = bpy.props.FloatProperty(
        name="Scale Value",
        default=1
    )
    bpy.utils.register_class(OBJECT_OT_ScaleOperator)
    bpy.utils.register_class(OBJECT_OT_ResetScaleOperator)
    bpy.utils.register_class(MoveObjectOperator)
    bpy.utils.register_class(DuplicateAndMoveOperator)
    bpy.utils.register_class(OBJECT_OT_RoundLocation)
    bpy.utils.register_class(OBJECT_OT_RoundRotation)
    bpy.utils.register_class(OBJECT_OT_RoundScale)
    bpy.utils.register_class(SetPropertyOperator)
    bpy.utils.register_class(OBJECT_OT_RandomRotationAll)
    bpy.utils.register_class(OBJECT_OT_RandomRotationX)
    bpy.utils.register_class(OBJECT_OT_RandomRotationY)
    bpy.utils.register_class(OBJECT_OT_RandomRotationZ)
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.duplicate_objects = bpy.props.BoolProperty(
        name="Instance Objects",
        default=False
    )

    bpy.types.Scene.show_roundup_section = bpy.props.BoolProperty(
        name="Show Round Up Section",
        default=True
    )
    bpy.types.Scene.show_move_to_section = bpy.props.BoolProperty(
        name="Show Move To Section",
        default=True
    )
    bpy.types.Scene.show_random_rotation_section = bpy.props.BoolProperty(
        name="Show Random Rotation Section",
        default=True
    )
    bpy.types.Scene.show_mirror_section = bpy.props.BoolProperty(
        name="Show Mirror Section",
        default=True
    )
    bpy.types.Scene.show_scale_section = bpy.props.BoolProperty(
        name="Show Scale Section",
        default=True
    )
    bpy.types.Scene.show_rotate_section = bpy.props.BoolProperty(
        name="Show Rotate Section",
        default=True
    )
    bpy.types.Scene.show_move_section = bpy.props.BoolProperty(
        name="Show Move Section",
        default=True
    )


def unregister():
    del bpy.types.Scene.move_value
    del bpy.types.Scene.movement_type
    bpy.utils.unregister_class(OBJECT_PT_MoveOperatorPanel)
    bpy.utils.unregister_class(OBJECT_OT_MoveOperator)
    bpy.utils.unregister_class(OBJECT_OT_ResetLocationOperator)
    del bpy.types.Scene.rotate_value_degrees
    del bpy.types.Scene.rotation_increment_type
    bpy.utils.unregister_class(OBJECT_OT_RotateOperator)
    bpy.utils.unregister_class(OBJECT_OT_ResetRotationOperator)
    del bpy.types.Scene.scale_value
    bpy.utils.unregister_class(OBJECT_OT_ScaleOperator)
    bpy.utils.unregister_class(OBJECT_OT_ResetScaleOperator)
    bpy.utils.unregister_class(MoveObjectOperator)
    bpy.utils.unregister_class(DuplicateAndMoveOperator)
    bpy.utils.unregister_class(OBJECT_OT_RoundLocation)
    bpy.utils.unregister_class(OBJECT_OT_RoundRotation)
    bpy.utils.unregister_class(OBJECT_OT_RoundScale)
    bpy.utils.unregister_class(SetPropertyOperator)
    bpy.utils.unregister_class(OBJECT_OT_RandomRotationAll)
    bpy.utils.unregister_class(OBJECT_OT_RandomRotationX)
    bpy.utils.unregister_class(OBJECT_OT_RandomRotationY)
    bpy.utils.unregister_class(OBJECT_OT_RandomRotationZ)
    for cls in classes:
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.duplicate_objects

    del bpy.types.Scene.show_roundup_section
    del bpy.types.Scene.show_move_to_section
    del bpy.types.Scene.show_random_rotation_section
    del bpy.types.Scene.show_mirror_section
    del bpy.types.Scene.show_scale_section
    del bpy.types.Scene.show_rotate_section
    del bpy.types.Scene.show_move_section
    del bpy.types.Scene.show_all_sections


if __name__ == "__main__":
    register()
