import bpy
import os
import json
from bpy.props import StringProperty, CollectionProperty, PointerProperty, IntProperty, EnumProperty, BoolProperty

def update_skeleton_enum(self, context):
    items = []
    unreal_directory = bpy.context.scene.unreal_directory
    skeleton_file_path = os.path.join(unreal_directory, "usync/usync_armature", "skeleton_paths.json")
    if os.path.exists(skeleton_file_path):
        with open(skeleton_file_path, 'r') as f:
            data = json.load(f)
            if "skeletons" in data:
                items = [(path, key, path) for skeleton in data["skeletons"] for key, path in skeleton.items()]
    return items

def refresh_skeleton_enum(self, context):
    bpy.types.Scene.custom_skeleton_list = EnumProperty(
        name="Skeleton",
        description="Choose a skeleton",
        items=update_skeleton_enum,
    )
    bpy.utils.unregister_class(Custom_PT_ArmatureAnimExport)
    bpy.utils.register_class(Custom_PT_ArmatureAnimExport)

class Custom_WhitelistArmaturesAnim(bpy.types.PropertyGroup):
    object: PointerProperty(type=bpy.types.Object)
    file_name: StringProperty(name="File Name", default="RenameMe")
    directory_path: StringProperty(name="Directory Path", default="Animation/")
    skeleton: EnumProperty(name="Skeleton", items=update_skeleton_enum)

class Custom_OT_WhitelistArmatureAddAnim(bpy.types.Operator):
    bl_idname = "object.custom_armature_add_anim"
    bl_label = "Add Selected Armatures to Animation Whitelist"

    def execute(self, context):
        scene = context.scene
        selected_armatures = [obj for obj in bpy.context.selected_objects if obj.type == 'ARMATURE']

        if selected_armatures:
            whitelist = scene.custom_armature_whitelist_anim
            existing_armatures = {item.object for item in whitelist}
            added_count = 0

            for arm in selected_armatures:
                if arm not in existing_armatures:
                    item = whitelist.add()
                    item.object = arm
                    item.file_name = arm.name + "_anim"  # Update file_name
                    item.directory_path = context.scene.custom_base_path_anim + arm.name  # Use user-defined base path
                    added_count += 1

            if added_count:
                scene.custom_armature_index_anim = len(whitelist) - 1
                self.report({'INFO'}, f"Added {added_count} armature(s) to animation whitelist")
            else:
                self.report({'INFO'}, "No new armatures added; selected armatures are already in the animation whitelist")
        else:
            self.report({'INFO'}, "No selected armature objects to add to animation whitelist")

        return {'FINISHED'}

class Custom_OT_WhitelistArmatureRemoveAnim(bpy.types.Operator):
    bl_idname = "object.custom_armature_remove_anim"
    bl_label = "Remove Armature from Animation Whitelist"

    def execute(self, context):
        scene = context.scene
        index = scene.custom_armature_index_anim
        whitelist = scene.custom_armature_whitelist_anim
        whitelist.remove(index)
        scene.custom_armature_index_anim = min(max(0, index - 1), len(whitelist) - 1)
        return {'FINISHED'}

class Custom_OT_SelectItemArmatureAnim(bpy.types.Operator):
    bl_idname = "object.custom_select_item_armature_anim"
    bl_label = "Select Highlighted Item"
    index: IntProperty()

    def execute(self, context):
        scene = context.scene
        whitelist = scene.custom_armature_whitelist_anim

        if self.index >= 0 and self.index < len(whitelist):
            obj = whitelist[self.index].object
            if obj:
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                context.view_layer.objects.active = obj
        else:
            self.report({'WARNING'}, "Invalid index for selection")

        return {'FINISHED'}

class Custom_UL_WhitelistArmaturesAnim(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if item.object:
            row = layout.row()
            row.label(text=item.object.name)
            row.operator("object.custom_select_item_armature_anim", icon='RESTRICT_SELECT_OFF', text="Select").index = index

class Custom_PT_ArmatureAnimExport(bpy.types.Panel):
    bl_label = "Unreal Animation Export"
    bl_idname = "PT_UnrealArmatureAnimExport"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene


        layout.operator("object.custom_export_armature_anim", text="Export Animation", icon="ARMATURE_DATA")
        layout.prop(scene, "custom_base_path_anim", text="Base Path") 
        layout.prop(scene, "export_deform_bones_only_anim")

        layout.label(text="Export Animations:")
        row = layout.row()
        row.template_list("Custom_UL_WhitelistArmaturesAnim", "", scene, "custom_armature_whitelist_anim", scene, "custom_armature_index_anim")
        col = row.column()
        col.operator("object.custom_armature_add_anim", icon='ADD', text="")
        col.operator("object.custom_armature_remove_anim", icon='REMOVE', text="")

        if len(scene.custom_armature_whitelist_anim) > 0:
            item = scene.custom_armature_whitelist_anim[scene.custom_armature_index_anim]
            layout.label(text="Settings for: " + item.object.name)
            layout.prop(item, "file_name", text="File Name")
            
            row = layout.row(align=True)
            row.prop(item, "directory_path", text="Unreal Dir")
            row.operator("object.custom_browse_unreal_dir_animation", text="", icon='FILE_FOLDER')
            
            layout.prop(item, "skeleton", text="Skeleton")

class Custom_OT_BrowseJsonDirectory(bpy.types.Operator):
    bl_idname = "object.custom_browse_json_directory"
    bl_label = "Browse JSON Directory"

    directory: StringProperty(subtype='DIR_PATH')

    def execute(self, context):
        context.scene.custom_json_directory_armature_anim = self.directory
        refresh_skeleton_enum(self, context)
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

class Custom_OT_RefreshSkeletonList(bpy.types.Operator):
    bl_idname = "object.custom_refresh_skeleton_list"
    bl_label = "Refresh Skeleton List"

    def execute(self, context):
        refresh_skeleton_enum(self, context)
        return {'FINISHED'}

class Custom_OT_ExportArmatureAnim(bpy.types.Operator):
    bl_idname = "object.custom_export_armature_anim"
    bl_label = "Export Armature Animation"

    def execute(self, context):
        scene = context.scene
        export_deform_bones_only_anim = scene.export_deform_bones_only_anim
        whitelist_armatures = [obj for obj in scene.custom_armature_whitelist_anim if obj.object and obj.object.name in bpy.context.view_layer.objects]

        for item in whitelist_armatures:
            if not item.file_name or not item.directory_path:
                self.report({'ERROR'}, "Please specify the export path and file name for each whitelist item")
                return {'CANCELLED'}

            if not item.skeleton:
                self.report({'ERROR'}, "No skeleton selected for some items, please set the project directory")
                return {'CANCELLED'}

            # Ensure we are not in edit or pose mode
            if bpy.context.object and bpy.context.object.mode in {'EDIT', 'POSE'}:
                bpy.ops.object.mode_set(mode='OBJECT')

            # Use only the usync_animation directory
            full_export_directory = os.path.join(bpy.path.abspath(context.scene.unreal_directory), "usync/usync_animation")

            # Construct the full export path with file name using os.path.join
            export_path = os.path.join(full_export_directory, item.file_name + "." + scene.custom_export_format_armature_anim.lower())

            # Create export directory if it doesn't exist
            if not os.path.exists(full_export_directory):
                os.makedirs(full_export_directory)

            bpy.ops.object.select_all(action='DESELECT')
            if item.object.name in bpy.context.view_layer.objects:
                item.object.select_set(True)
                for obj in bpy.data.objects:
                    if obj.parent == item.object and obj.type in {'ARMATURE'} and obj.name in bpy.context.view_layer.objects:
                        obj.select_set(True)

            if scene.custom_export_format_armature_anim == 'FBX':
                bpy.ops.export_scene.fbx(
                    filepath=export_path,
                    use_selection=True,
                    global_scale=1.0,
                    apply_scale_options='FBX_SCALE_ALL',
                    add_leaf_bones=False,
                    mesh_smooth_type='FACE',
                    bake_space_transform=False,
                    object_types={'ARMATURE'},
                    bake_anim=True,
                    use_armature_deform_only=export_deform_bones_only_anim
                )

            json_data = {
                "directory": item.directory_path,
                "skeleton": item.skeleton
            }
            json_file_path = os.path.join(full_export_directory, item.file_name + ".json")
            with open(json_file_path, 'w') as json_file:
                json.dump(json_data, json_file, indent=4)
        self.report({'INFO'}, "Animation's exported successfully")
        return {'FINISHED'}

class CUSTOM_OT_BrowseUnrealDirAnimation(bpy.types.Operator):
    bl_idname = "object.custom_browse_unreal_dir_animation"
    bl_label = "Browse Unreal Directory"
    
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    
    def execute(self, context):
        scene = context.scene
        item = scene.custom_armature_whitelist_anim[scene.custom_armature_index_anim]
        # Get the path relative to the Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        rel_path = os.path.relpath(self.directory, content_dir)
        # Normalize path separators to forward slashes
        item.directory_path = rel_path.replace('\\', '/')
        return {'FINISHED'}
    
    def invoke(self, context, event):
        scene = context.scene
        item = scene.custom_armature_whitelist_anim[scene.custom_armature_index_anim]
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
    bpy.utils.register_class(Custom_WhitelistArmaturesAnim)
    bpy.utils.register_class(Custom_OT_WhitelistArmatureAddAnim)
    bpy.utils.register_class(Custom_OT_WhitelistArmatureRemoveAnim)
    bpy.utils.register_class(Custom_UL_WhitelistArmaturesAnim)
    bpy.utils.register_class(Custom_OT_ExportArmatureAnim)
    bpy.utils.register_class(Custom_OT_SelectItemArmatureAnim)
    bpy.utils.register_class(Custom_OT_BrowseJsonDirectory)
    bpy.utils.register_class(Custom_OT_RefreshSkeletonList)
    bpy.utils.register_class(Custom_PT_ArmatureAnimExport)
    bpy.utils.register_class(CUSTOM_OT_BrowseUnrealDirAnimation)
    bpy.types.Scene.custom_armature_whitelist_anim = CollectionProperty(type=Custom_WhitelistArmaturesAnim)
    bpy.types.Scene.custom_armature_index_anim = IntProperty()
    bpy.types.Scene.unreal_directory = StringProperty(name="Unreal Directory", default="")
    bpy.types.Scene.custom_base_path_anim = StringProperty(default="Animation/")  # New base path property
    bpy.types.Scene.custom_export_format_armature_anim = EnumProperty(
        name="Export Format",
        description="Choose the format to export",
        items=[('FBX', "FBX", "Export as FBX")],
        default='FBX'
    )
    bpy.types.Scene.export_deform_bones_only_anim = BoolProperty(
        name="Export Deform Bones Only",
        description="Export only deform bones in the armature",
        default=True
    )
    refresh_skeleton_enum(None, None)

def unregister():
    bpy.utils.unregister_class(Custom_WhitelistArmaturesAnim)
    bpy.utils.unregister_class(Custom_OT_WhitelistArmatureAddAnim)
    bpy.utils.unregister_class(Custom_OT_WhitelistArmatureRemoveAnim)
    bpy.utils.unregister_class(Custom_UL_WhitelistArmaturesAnim)
    bpy.utils.unregister_class(Custom_OT_ExportArmatureAnim)
    bpy.utils.unregister_class(Custom_OT_SelectItemArmatureAnim)
    bpy.utils.unregister_class(Custom_OT_BrowseJsonDirectory)
    bpy.utils.unregister_class(Custom_OT_RefreshSkeletonList)
    bpy.utils.unregister_class(Custom_PT_ArmatureAnimExport)
    bpy.utils.unregister_class(CUSTOM_OT_BrowseUnrealDirAnimation)
    del bpy.types.Scene.custom_armature_whitelist_anim
    del bpy.types.Scene.custom_armature_index_anim
    del bpy.types.Scene.unreal_directory
    del bpy.types.Scene.custom_base_path_anim  # Remove the base path property
    del bpy.types.Scene.custom_export_format_armature_anim
    del bpy.types.Scene.export_deform_bones_only_anim

if __name__ == "__main__":
    register()
