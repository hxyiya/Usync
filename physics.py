import bpy

class OBJECT_PT_rigidbody_tools(bpy.types.Panel):
    bl_label = "Physics Placement"
    bl_idname = "OBJECT_PT_rigidbody_tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    @classmethod
    def poll(cls, context):
        return context.object is not None

    def draw(self, context):
        layout = self.layout

        # Add Passive Rigid Body Button
        box = layout.box()
        row = box.row()
        row.label(text="Add Rigid Body", icon="PHYSICS")

        layout.operator("rigidbody.add_active", text="Add Active")
        layout.operator("rigidbody.add_passive", text="Add Passive")

        # Collision Shape Buttons
        box = layout.box()
        row = box.row()
        row.label(text="Collision Shape", icon="MESH_CUBE")

        layout.operator("rigidbody.change_shape_convex", text="Convex Hull", icon='MESH_ICOSPHERE')
        layout.operator("rigidbody.change_shape_mesh", text="Mesh", icon='MESH_CUBE')

        # Play/Pause Timeline Button
        box = layout.box()
        row = box.row()
        row.label(text="Simulate", icon="PLAY")
        layout.operator("rigidbody.play_pause_timeline", text="Play/Pause Timeline", icon='TIME')
        # Reset Playhead Button
        layout.operator("rigidbody.reset_playhead", text="Reset Playhead", icon='REW')

        # Remove Rigid Body Button
        box = layout.box()
        row = box.row()
        row.label(text="Apply Sim", icon="TOOL_SETTINGS")
        layout.operator("rigidbody.remove_all", text="Apply All Rigid Bodies", icon='CHECKMARK')
        layout.operator("rigidbody.remove_and_reset", text="Remove All and Reset", icon='X')



class OBJECT_OT_add_passive(bpy.types.Operator):
    bl_idname = "rigidbody.add_passive"
    bl_label = "Add Passive to Selected"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_add(type='COLLISION')
            bpy.ops.rigidbody.object_add(type='PASSIVE')

        return {'FINISHED'}


class OBJECT_OT_add_active(bpy.types.Operator):
    bl_idname = "rigidbody.add_active"
    bl_label = "Add Active to Selected"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_add(type='COLLISION')
            bpy.ops.rigidbody.object_add(type='ACTIVE')

        return {'FINISHED'}


class OBJECT_OT_change_shape_convex(bpy.types.Operator):
    bl_idname = "rigidbody.change_shape_convex"
    bl_label = "Change Collision Shape to Convex Hull"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            if obj.rigid_body:
                obj.rigid_body.collision_shape = 'CONVEX_HULL'

        return {'FINISHED'}


class OBJECT_OT_change_shape_mesh(bpy.types.Operator):
    bl_idname = "rigidbody.change_shape_mesh"
    bl_label = "Change Collision Shape to Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            if obj.rigid_body:
                obj.rigid_body.collision_shape = 'MESH'

        return {'FINISHED'}


class OBJECT_OT_remove_all(bpy.types.Operator):
    bl_idname = "rigidbody.remove_all"
    bl_label = "Remove All Rigid Bodies"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        rigidbody_objects = [obj for obj in bpy.context.scene.objects if obj.rigid_body]

        # Store the objects' transforms before removing rigid body
        transforms = {obj: obj.matrix_world.copy() for obj in rigidbody_objects}

        for obj in rigidbody_objects:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.rigidbody.object_remove()

        # Restore the objects' transforms
        for obj, transform in transforms.items():
            obj.matrix_world = transform

        return {'FINISHED'}
    
class OBJECT_OT_play_pause_timeline(bpy.types.Operator):
    bl_idname = "rigidbody.play_pause_timeline"
    bl_label = "Play/Pause Timeline"
    bl_options = {'REGISTER'}

    def execute(self, context):
        if bpy.context.screen.is_animation_playing:
            bpy.ops.screen.animation_play(reverse=True)
        else:
            bpy.ops.screen.animation_play()

        return {'FINISHED'}

class OBJECT_OT_reset_playhead(bpy.types.Operator):
    bl_idname = "rigidbody.reset_playhead"
    bl_label = "Reset Playhead to First Frame"
    bl_options = {'REGISTER'}

    def execute(self, context):
        bpy.context.scene.frame_set(1)
        return {'FINISHED'}
    
class OBJECT_OT_remove_and_reset(bpy.types.Operator):
    bl_idname = "rigidbody.remove_and_reset"
    bl_label = "Remove All Rigid Bodies and Reset"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # Reset the playhead to the first frame
        bpy.context.scene.frame_set(1)

        rigidbody_objects = [obj for obj in bpy.context.scene.objects if obj.rigid_body]

        # Store the objects' transforms before removing rigid body
        transforms = {obj: obj.matrix_world.copy() for obj in rigidbody_objects}

        for obj in rigidbody_objects:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.rigidbody.object_remove()

        # Restore the objects' transforms
        for obj, transform in transforms.items():
            obj.matrix_world = transform

        return {'FINISHED'}

def register():
    bpy.utils.register_class(OBJECT_PT_rigidbody_tools)
    bpy.utils.register_class(OBJECT_OT_add_passive)
    bpy.utils.register_class(OBJECT_OT_add_active)
    bpy.utils.register_class(OBJECT_OT_change_shape_convex)
    bpy.utils.register_class(OBJECT_OT_change_shape_mesh)
    bpy.utils.register_class(OBJECT_OT_remove_all)
    bpy.utils.register_class(OBJECT_OT_play_pause_timeline)
    bpy.utils.register_class(OBJECT_OT_reset_playhead)
    bpy.utils.register_class(OBJECT_OT_remove_and_reset)

def unregister():
    bpy.utils.unregister_class(OBJECT_OT_remove_and_reset)
    bpy.utils.unregister_class(OBJECT_OT_reset_playhead)
    bpy.utils.unregister_class(OBJECT_OT_play_pause_timeline)
    bpy.utils.unregister_class(OBJECT_OT_remove_all)
    bpy.utils.unregister_class(OBJECT_OT_change_shape_mesh)
    bpy.utils.unregister_class(OBJECT_OT_change_shape_convex)
    bpy.utils.unregister_class(OBJECT_OT_add_active)
    bpy.utils.unregister_class(OBJECT_OT_add_passive)
    bpy.utils.unregister_class(OBJECT_PT_rigidbody_tools)

if __name__ == "__main__":
    register()