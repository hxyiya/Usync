import bpy
import os
import json
from bpy.props import StringProperty, CollectionProperty, PointerProperty, IntProperty, BoolProperty, EnumProperty

# Custom panel for armature and skinned mesh export settings
class Custom_PT_ArmatureExport(bpy.types.Panel):
    bl_label = "Unreal Character Export"
    bl_idname = "PT_UnrealArmatureMeshExport"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene


        layout.operator("object.custom_export_armature_mesh", text="Export Character", icon="BONE_DATA")
        layout.prop(scene, "custom_base_path_armature", text="Base Path")
        layout.prop(scene, "export_deform_bones_only")

        layout.label(text="Export Armatures:")
        row = layout.row()
        row.template_list("Custom_UL_WhitelistArmatures", "", scene, "custom_armature_whitelist", scene, "custom_armature_index")
        col = row.column()
        col.operator("object.custom_armature_add", icon='ADD', text="")
        col.operator("object.custom_armature_remove", icon='REMOVE', text="")

        # Individual settings for each armature in the whitelist
        if scene.custom_armature_index >= 0 and scene.custom_armature_index < len(scene.custom_armature_whitelist):
            # Buttons to manage the entire list
            layout.separator()
            row = layout.row()
            row.operator("object.custom_clear_whitelist", text="Clear List", icon="X")
            # Restore GLB settings
            #row.operator("object.custom_set_all_fbx", text="Set All FBX")
            #row.operator("object.custom_set_all_glb", text="Set All GLB")

            item = scene.custom_armature_whitelist[scene.custom_armature_index]
            layout.label(text="Settings for: " + item.object.name)
            # Restore format selection
            #layout.prop(item, "export_format", text="Export Format")
            layout.prop(item, "file_name", text="File Name")
            
            # Replace the single property with a row containing property and browse button
            row = layout.row(align=True)
            row.prop(item, "directory_path", text="Unreal Dir")
            row.operator("object.custom_browse_unreal_dir_armature", text="", icon='FILE_FOLDER')

# Manage armature whitelist
class Custom_WhitelistArmatures(bpy.types.PropertyGroup):
    object: PointerProperty(type=bpy.types.Object)
    export_format: EnumProperty(
        name="Export Format",
        description="Choose the format to export",
        items=[
            ('FBX', "FBX", "Export as FBX"),
            ('GLB', "GLB", "Export as GLB")
        ],
        default='FBX'
    )
    file_name: StringProperty(name="File Name", default="RenameMe")
    directory_path: StringProperty(name="Directory Path", default="Characters/")

class Custom_OT_WhitelistArmatureAdd(bpy.types.Operator):
    bl_idname = "object.custom_armature_add"
    bl_label = "Add Selected Armatures to Whitelist"

    def execute(self, context):
        scene = context.scene
        selected_armatures = [obj for obj in bpy.context.selected_objects if obj.type == 'ARMATURE']

        if selected_armatures:
            whitelist = scene.custom_armature_whitelist
            existing_armatures = {item.object for item in whitelist}
            added_count = 0

            for arm in selected_armatures:
                if arm not in existing_armatures:
                    item = whitelist.add()
                    item.object = arm
                    item.file_name = arm.name  # Set file name to armature name
                    item.directory_path = context.scene.custom_base_path_armature + arm.name  # Use user-defined base path
                    added_count += 1

            if added_count:
                scene.custom_armature_index = len(whitelist) - 1
                self.report({'INFO'}, f"Added {added_count} armature(s) to whitelist")
            else:
                self.report({'INFO'}, "No new armatures added; selected armatures are already in the whitelist")
        else:
            self.report({'INFO'}, "No selected armature objects to add to whitelist")

        return {'FINISHED'}

class Custom_OT_WhitelistArmatureRemove(bpy.types.Operator):
    bl_idname = "object.custom_armature_remove"
    bl_label = "Remove Armature from Whitelist"

    def execute(self, context):
        scene = context.scene
        index = scene.custom_armature_index
        whitelist = scene.custom_armature_whitelist
        whitelist.remove(index)
        scene.custom_armature_index = min(max(0, index - 1), len(whitelist) - 1)
        return {'FINISHED'}

class Custom_OT_WhitelistArmatureClear(bpy.types.Operator):
    bl_idname = "object.custom_clear_whitelist"
    bl_label = "Clear Armature Whitelist"

    def execute(self, context):
        scene = context.scene
        scene.custom_armature_whitelist.clear()
        scene.custom_armature_index = -1
        self.report({'INFO'}, "Whitelist cleared")
        return {'FINISHED'}

class Custom_OT_SetAllFBX(bpy.types.Operator):
    bl_idname = "object.custom_set_all_fbx"
    bl_label = "Set All to FBX"

    def execute(self, context):
        scene = context.scene
        for item in scene.custom_armature_whitelist:
            item.export_format = 'FBX'
        self.report({'INFO'}, "All items set to FBX")
        return {'FINISHED'}

class Custom_OT_SetAllGLB(bpy.types.Operator):
    bl_idname = "object.custom_set_all_glb"
    bl_label = "Set All to GLB"

    def execute(self, context):
        scene = context.scene
        for item in scene.custom_armature_whitelist:
            item.export_format = 'GLB'
        self.report({'INFO'}, "All items set to GLB")
        return {'FINISHED'}

class Custom_OT_SelectItemArmature(bpy.types.Operator):
    bl_idname = "object.custom_select_item_armature"
    bl_label = "Select Highlighted Item"
    index: IntProperty()

    def execute(self, context):
        scene = context.scene
        whitelist = scene.custom_armature_whitelist

        if self.index >= 0 and self.index < len(whitelist):
            obj = whitelist[self.index].object
            if obj:
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                context.view_layer.objects.active = obj
        else:
            self.report({'WARNING'}, "Invalid index for selection")

        return {'FINISHED'}

class Custom_UL_WhitelistArmatures(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if item.object:
            row = layout.row()
            row.label(text=item.object.name)
            row.operator("object.custom_select_item_armature", icon='RESTRICT_SELECT_OFF', text="Select").index = index

class Custom_OT_ExportArmatureMesh(bpy.types.Operator):
    bl_idname = "object.custom_export_armature_mesh"
    bl_label = "Export Armature"

    def execute(self, context):
        scene = context.scene
        export_deform_bones_only = scene.export_deform_bones_only
        whitelist_armatures = [item for item in scene.custom_armature_whitelist if item.object and item.object.name in bpy.context.view_layer.objects]

        if not whitelist_armatures:
            self.report({'ERROR'}, "No armatures in the whitelist to export")
            return {'CANCELLED'}

        if bpy.context.object and bpy.context.object.mode in {'EDIT', 'POSE'}:
            bpy.ops.object.mode_set(mode='OBJECT')

        additional_directory = "usync/usync_armature"
        full_export_directory = os.path.join(bpy.path.abspath(context.scene.unreal_directory), additional_directory)

        if not os.path.exists(full_export_directory):
            os.makedirs(full_export_directory)

        # Store original transformations and pose states
        original_transforms = {}
        original_pose_positions = {}

        try:
            for item in whitelist_armatures:
                arm = item.object
                export_format = item.export_format
                file_name = item.file_name
                directory_path = item.directory_path

                export_path = os.path.join(full_export_directory, file_name + "." + export_format.lower())

                bpy.ops.object.select_all(action='DESELECT')
                if arm.name in bpy.context.view_layer.objects:
                    # Store and set pose position to REST
                    original_pose_positions[arm.name] = arm.data.pose_position
                    arm.data.pose_position = 'REST'
                    
                    # Store transforms
                    original_transforms[arm.name] = (arm.location.copy(), arm.rotation_euler.copy(), arm.scale.copy())
                    arm.location = (0, 0, 0)
                    arm.rotation_euler = (0, 0, 0)
                    arm.scale = (1, 1, 1)
                    arm.select_set(True)
                    
                    for obj in bpy.data.objects:
                        if obj.parent == arm and (obj.type == 'MESH' and (obj.parent_bone or obj.parent_type == 'OBJECT')) and obj.name in bpy.context.view_layer.objects:
                            original_transforms[obj.name] = (obj.location.copy(), obj.rotation_euler.copy(), obj.scale.copy())
                            obj.location = (0, 0, 0)
                            obj.rotation_euler = (0, 0, 0)
                            obj.scale = (1, 1, 1)
                            obj.select_set(True)

                    if export_format == 'GLB':
                        bpy.ops.export_scene.gltf(
                            filepath=export_path,
                            export_format='GLB',
                            use_selection=True,
                            export_apply=True,
                            export_animations=False,
                            export_materials='EXPORT',
                            export_image_format='JPEG',
                            export_image_quality=100,
                            export_def_bones=export_deform_bones_only,
                            export_skins=True,
                            export_all_influences=True
                        )
                    elif export_format == 'FBX':
                        bpy.ops.export_scene.fbx(
                            filepath=export_path,
                            use_selection=True,
                            global_scale=1.0,
                            apply_scale_options='FBX_SCALE_ALL',
                            add_leaf_bones=False,
                            mesh_smooth_type='FACE',
                            bake_space_transform=False,
                            object_types={'ARMATURE', 'MESH'},
                            bake_anim=False,
                            use_armature_deform_only=export_deform_bones_only
                        )

                    bpy.ops.object.select_all(action='DESELECT')
                    if arm.name in bpy.context.view_layer.objects:
                        arm.select_set(True)

                    json_data = {
                        "directory": directory_path
                    }
                    json_file_path = os.path.join(full_export_directory, file_name + ".json")
                    with open(json_file_path, 'w') as json_file:
                        json.dump(json_data, json_file, indent=4)

        finally:
            # Restore original transformations and pose positions
            for obj_name, (location, rotation, scale) in original_transforms.items():
                obj = bpy.data.objects.get(obj_name)
                if obj:
                    obj.location = location
                    obj.rotation_euler = rotation
                    obj.scale = scale
                    
                    # Restore pose position if it was an armature
                    if obj_name in original_pose_positions:
                        obj.data.pose_position = original_pose_positions[obj_name]

        self.report({'INFO'}, "Character's exported successfully")
        return {'FINISHED'}

class CUSTOM_OT_BrowseUnrealDirArmature(bpy.types.Operator):
    bl_idname = "object.custom_browse_unreal_dir_armature"
    bl_label = "Browse Unreal Directory"
    
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    
    def execute(self, context):
        scene = context.scene
        item = scene.custom_armature_whitelist[scene.custom_armature_index]
        # Get the path relative to the Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        rel_path = os.path.relpath(self.directory, content_dir)
        # Normalize path separators to forward slashes
        item.directory_path = rel_path.replace('\\', '/')
        return {'FINISHED'}
    
    def invoke(self, context, event):
        scene = context.scene
        item = scene.custom_armature_whitelist[scene.custom_armature_index]
        # Start browsing from Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        if not os.path.exists(content_dir):
            os.makedirs(content_dir)
        
        # Convert forward slashes to system separators for file browsing
        item_dir = item.directory_path.replace('/', os.sep) if item.directory_path else ""
        start_path = os.path.join(content_dir, item_dir) if item_dir else content_dir
        self.directory = start_path if os.path.exists(start_path) else content_dir
        
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

def register():
    bpy.utils.register_class(Custom_WhitelistArmatures)
    bpy.utils.register_class(Custom_OT_WhitelistArmatureAdd)
    bpy.utils.register_class(Custom_OT_WhitelistArmatureRemove)
    bpy.utils.register_class(Custom_OT_WhitelistArmatureClear)
    bpy.utils.register_class(Custom_OT_SetAllFBX)
    bpy.utils.register_class(Custom_OT_SetAllGLB)
    bpy.utils.register_class(Custom_UL_WhitelistArmatures)
    bpy.utils.register_class(Custom_OT_ExportArmatureMesh)
    bpy.utils.register_class(Custom_OT_SelectItemArmature)
    bpy.utils.register_class(Custom_PT_ArmatureExport)
    bpy.types.Scene.custom_armature_whitelist = CollectionProperty(type=Custom_WhitelistArmatures)
    bpy.types.Scene.custom_armature_index = IntProperty()
    bpy.types.Scene.custom_base_path_armature = StringProperty(default="Characters/")  # New base path property

    bpy.types.Scene.unreal_directory = StringProperty(subtype='DIR_PATH', default="//export")
    bpy.types.Scene.export_deform_bones_only = BoolProperty(
        name="Export Deform Bones Only",
        description="Export only deform bones in the armature",
        default=True
    )

    bpy.utils.register_class(CUSTOM_OT_BrowseUnrealDirArmature)

def unregister():
    bpy.utils.unregister_class(Custom_WhitelistArmatures)
    bpy.utils.unregister_class(Custom_OT_WhitelistArmatureAdd)
    bpy.utils.unregister_class(Custom_OT_WhitelistArmatureRemove)
    bpy.utils.unregister_class(Custom_OT_WhitelistArmatureClear)
    bpy.utils.unregister_class(Custom_OT_SetAllFBX)
    bpy.utils.unregister_class(Custom_OT_SetAllGLB)
    bpy.utils.unregister_class(Custom_UL_WhitelistArmatures)
    bpy.utils.unregister_class(Custom_OT_ExportArmatureMesh)
    bpy.utils.unregister_class(Custom_OT_SelectItemArmature)
    bpy.utils.unregister_class(Custom_PT_ArmatureExport)
    del bpy.types.Scene.custom_armature_whitelist
    del bpy.types.Scene.custom_armature_index
    del bpy.types.Scene.custom_base_path_armature  # Remove the base path property
    del bpy.types.Scene.unreal_directory
    del bpy.types.Scene.export_deform_bones_only

    bpy.utils.unregister_class(CUSTOM_OT_BrowseUnrealDirArmature)

if __name__ == "__main__":
    register()