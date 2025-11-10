import bpy
import os
import json
from bpy.props import StringProperty, CollectionProperty, PointerProperty, IntProperty, BoolProperty, EnumProperty

# Define a custom panel for the whitelist and export settings
class Custom_PT_CustomPanel(bpy.types.Panel):
    bl_label = "Unreal Mesh Export"
    bl_idname = "PT_UnrealExport"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # Export settings: file path, file name, and directory inputs
        layout.operator("object.custom_export", text="Export Mesh", icon="MESH_MONKEY")

        # Add the "Delete All Actions" button
        layout.operator("object.custom_delete_all_actions", text="Delete All Actions", icon="TRASH")

        layout.prop(scene, "custom_base_path", text="Base Path")

        layout.label(text="Export Objects:")
        row = layout.row()
        row.template_list("Custom_UL_WhitelistItems", "", scene, "custom_whitelist_objects", scene, "custom_whitelist_index")
        col = row.column()
        col.operator("object.custom_whitelist_add", icon='ADD', text="")
        col.operator("object.custom_whitelist_remove", icon='REMOVE', text="")

        # Display settings for the selected whitelist item
        if scene.custom_whitelist_index >= 0 and scene.custom_whitelist_index < len(scene.custom_whitelist_objects):
            # Add new buttons below the list
            row = layout.row()
            row.operator("object.custom_clear_whitelist_unique", text="Clear List", icon="X")
            row.operator("object.custom_set_all_fbx_unique", text="Set All FBX")
            row.operator("object.custom_set_all_glb_unique", text="Set All GLB")

            item = scene.custom_whitelist_objects[scene.custom_whitelist_index]
            layout.label(text="Settings for: " + item.object.name)
            layout.prop(item, "export_format", text="Export Format")
            layout.prop(item, "export_filename", text="File Name")
            
            # Replace the single property with a row containing property and browse button
            row = layout.row(align=True)
            row.prop(item, "unreal_directory", text="Unreal Dir")
            row.operator("object.custom_browse_unreal_dir_mesh", text="", icon='FILE_FOLDER')
            
            #layout.prop(item, "export_collision", text="Export Collision UCX_")
            layout.prop(item, "export_all_children", text="Export All Children")

# Custom operator to manage whitelist
class Custom_WhitelistProperties(bpy.types.PropertyGroup):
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
    export_filename: StringProperty(default="RenameMe")
    unreal_directory: StringProperty(default="Meshes/")
    #export_collision: BoolProperty(default=False)
    include_in_export: BoolProperty(default=True, name="Include in Export")
    export_all_children: BoolProperty(default=False, name="Export All Children")

# Define the operator to delete keyframes
class Custom_OT_DeleteKeyframes(bpy.types.Operator):
    bl_idname = "object.custom_delete_keyframes"
    bl_label = "Delete Keyframes"

    def execute(self, context):
        scene = context.scene
        whitelist_objects = [item.object for item in scene.custom_whitelist_objects if item.object is not None]
        
        for obj in whitelist_objects:
            obj.animation_data_clear()  # This removes all animation data
            self.report({'INFO'}, f"Deleted keyframes for {obj.name}")
        
        return {'FINISHED'}

class Custom_OT_WhitelistAdd(bpy.types.Operator):
    bl_idname = "object.custom_whitelist_add"
    bl_label = "Add Selected Objects to Whitelist"

    def collect_mesh_objects(self, obj, mesh_objects):
        """Recursive function to collect all descendant mesh objects."""
        #if obj.type == 'MESH':
        # 移除类型检查，支持所有类型的对象
        mesh_objects.add(obj)

    def execute(self, context):
        scene = context.scene
        selected_objects = bpy.context.selected_objects
        whitelist = scene.custom_whitelist_objects
        existing_objects = {item.object for item in whitelist}
        added_count = 0
        mesh_objects = set()

        # Collect all mesh objects from selected and their children
        for obj in selected_objects:
            self.collect_mesh_objects(obj, mesh_objects)

        # Add new mesh objects to the whitelist
        for obj in mesh_objects:
            if obj not in existing_objects:
                item = whitelist.add()
                item.object = obj
                item.export_filename = obj.name  # Set default file name
                item.unreal_directory = context.scene.custom_base_path + obj.name  # Use user-defined base path
                added_count += 1

        if added_count:
            scene.custom_whitelist_index = len(whitelist) - 1
            self.report({'INFO'}, f"Added {added_count} object(s) to whitelist")
        else:
            self.report({'INFO'}, "No new objects added; selected objects are already in the whitelist")

        return {'FINISHED'}

class Custom_OT_WhitelistRemove(bpy.types.Operator):
    bl_idname = "object.custom_whitelist_remove"
    bl_label = "Remove Object from Whitelist"

    def execute(self, context):
        scene = context.scene
        index = scene.custom_whitelist_index
        whitelist = scene.custom_whitelist_objects
        if index >= 0 and index < len(whitelist):
            whitelist.remove(index)
            scene.custom_whitelist_index = min(max(0, index - 1), len(whitelist) - 1)
            self.report({'INFO'}, "Object removed from whitelist")
        else:
            self.report({'WARNING'}, "No valid object selected to remove")
        return {'FINISHED'}

class Custom_OT_ClearWhitelist_Unique(bpy.types.Operator):
    bl_idname = "object.custom_clear_whitelist_unique"
    bl_label = "Clear Whitelist"

    def execute(self, context):
        scene = context.scene
        scene.custom_whitelist_objects.clear()
        scene.custom_whitelist_index = -1
        self.report({'INFO'}, "Whitelist cleared")
        return {'FINISHED'}

class Custom_OT_SetAllFBX_Unique(bpy.types.Operator):
    bl_idname = "object.custom_set_all_fbx_unique"
    bl_label = "Set All to FBX"

    def execute(self, context):
        scene = context.scene
        if len(scene.custom_whitelist_objects) == 0:
            self.report({'WARNING'}, "Whitelist is empty. No items to set to FBX.")
            return {'CANCELLED'}
        for item in scene.custom_whitelist_objects:
            item.export_format = 'FBX'
        self.report({'INFO'}, "All items set to FBX format")
        return {'FINISHED'}

class Custom_OT_SetAllGLB_Unique(bpy.types.Operator):
    bl_idname = "object.custom_set_all_glb_unique"
    bl_label = "Set All to GLB"

    def execute(self, context):
        scene = context.scene
        if len(scene.custom_whitelist_objects) == 0:
            self.report({'WARNING'}, "Whitelist is empty. No items to set to GLB.")
            return {'CANCELLED'}
        for item in scene.custom_whitelist_objects:
            item.export_format = 'GLB'
        self.report({'INFO'}, "All items set to GLB format")
        return {'FINISHED'}

class Custom_OT_SelectItem(bpy.types.Operator):
    bl_idname = "object.custom_select_item"
    bl_label = "Select Highlighted Item"
    index: IntProperty()

    def execute(self, context):
        scene = context.scene
        whitelist_objects = scene.custom_whitelist_objects

        if self.index >= 0 and self.index < len(whitelist_objects):
            obj = whitelist_objects[self.index].object
            if obj:
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                context.view_layer.objects.active = obj

        return {'FINISHED'}

class Custom_UL_WhitelistItems(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if item.object:
            row = layout.row(align=True)
            row.prop(item, "include_in_export", text="")
            row.label(text=item.object.name)
            row.operator("object.custom_select_item", icon='RESTRICT_SELECT_OFF', text="Select").index = index

class Custom_OT_DeleteAllActions(bpy.types.Operator):
    bl_idname = "object.custom_delete_all_actions"
    bl_label = "Delete All Actions"
    
    def execute(self, context):
        # Iterate through all objects in the scene and remove actions
        for obj in bpy.data.objects:
            if obj.animation_data:
                obj.animation_data_clear()  # Remove all animation data
                self.report({'INFO'}, f"Deleted actions for {obj.name}")
                
        # Optionally, also remove unused actions from bpy.data.actions
        for action in bpy.data.actions:
            bpy.data.actions.remove(action)
            
        self.report({'INFO'}, "All actions deleted")
        return {'FINISHED'}

class Custom_OT_Export(bpy.types.Operator):
    bl_idname = "object.custom_export"
    bl_label = "Export Mesh"

    def execute(self, context):
        scene = context.scene

        # Filter objects based on include_in_export and type == 'MESH'
        whitelist_objects = [
            item for item in scene.custom_whitelist_objects
            if item.object is not None and item.include_in_export #and item.object.type == 'MESH'
        ]

        if not whitelist_objects:
            self.report({'ERROR'}, "No objects selected for export")
            return {'CANCELLED'}

        # Ensure there's a file path, file name, and directory defined
        if not scene.custom_export_filename or not scene.custom_export_directory:
            self.report({'ERROR'}, "Please specify the export path, file name, and directory")
            return {'CANCELLED'}

        # Add the extra directory to the base unreal directory
        additional_directory = "usync/usync_meshes"
        full_export_directory = os.path.join(bpy.path.abspath(context.scene.unreal_directory), additional_directory)

        # Create export directory if it doesn't exist
        if not os.path.exists(full_export_directory):
            os.makedirs(full_export_directory)

        for item in whitelist_objects:
            obj = item.object
            if obj:
                export_format = item.export_format.lower()
                export_filename = item.export_filename

                # Construct the full export path
                export_path = os.path.join(full_export_directory, export_filename + "." + export_format)

                # Deselect all objects before selecting the ones for export
                bpy.ops.object.select_all(action='DESELECT')

                # Store original transforms
                original_location = obj.location.copy()
                original_rotation = obj.rotation_euler.copy()
                original_scale = obj.scale.copy()

                # Reset transforms for export
                obj.location = (0, 0, 0)
                obj.rotation_euler = (0, 0, 0)
                obj.scale = (1, 1, 1)
                obj.select_set(True)

                # Handle UCX_ children if export_collision is enabled
                if item.export_all_children:
                    for child in obj.children:
                        
                            # Store original transforms for children
                            original_child_location = child.location.copy()
                            original_child_rotation = child.rotation_euler.copy()
                            original_child_scale = child.scale.copy()

                            child.location = (0, 0, 0)
                            child.rotation_euler = (0, 0, 0)
                            child.scale = (1, 1, 1)
                            child.select_set(True)  # Select UCX_ child for export
                            

                            # Export logic for child
                            if export_format == 'glb':
                                bpy.ops.export_scene.gltf(
                                    filepath=export_path,
                                    use_selection=True,
                                    export_format='GLB',
                                    export_materials='EXPORT',
                                    export_texcoords=True,
                                    export_normals=True,
                                    export_tangents=True,
                                    export_animations=False,
                                    will_save_settings=False
                                )
                            elif export_format == 'fbx':
                                bpy.ops.export_scene.fbx(
                                    filepath=export_path,
                                    use_selection=True,
                                    global_scale=1.0,
                                    apply_scale_options='FBX_SCALE_ALL',
                                    mesh_smooth_type='FACE',
                                    object_types={'MESH'}
                                )

                            # Restore original transforms for child
                            child.location = original_child_location
                            child.rotation_euler = original_child_rotation
                            child.scale = original_child_scale

                # Export logic for object
                if export_format == 'glb':
                    try:
                        bpy.ops.export_scene.gltf(
                            filepath=export_path,
                            use_selection=True,
                            export_format='GLB',
                            export_materials='EXPORT',
                            export_texcoords=True,
                            export_normals=True,
                            export_tangents=True,
                            export_animations=False,
                            will_save_settings=False
                        )
                    except Exception as e:
                        self.report({'ERROR'}, f"GLB export failed: {str(e)}")
                        return {'CANCELLED'}
                elif export_format == 'fbx':
                    bpy.ops.export_scene.fbx(
                        filepath=export_path,
                        use_selection=True,
                        apply_scale_options='FBX_SCALE_ALL',
                        mesh_smooth_type='FACE',
                        object_types={'ARMATURE', 'CAMERA', 'EMPTY', 'LIGHT', 'MESH', 'OTHER'}
                    )

                # Create the .json file with the directory information
                json_data = {
                    "directory": item.unreal_directory
                }
                json_file_path = os.path.join(full_export_directory, export_filename + ".json")
                with open(json_file_path, 'w') as json_file:
                    json.dump(json_data, json_file, indent=4)

                # Restore original transforms for object
                obj.location = original_location
                obj.rotation_euler = original_rotation
                obj.scale = original_scale

                # Deselect object after export
                obj.select_set(False)

        self.report({'INFO'}, "Export completed successfully")
        return {'FINISHED'}

# Add this operator class after the other operators
class CUSTOM_OT_BrowseUnrealDirMesh(bpy.types.Operator):
    bl_idname = "object.custom_browse_unreal_dir_mesh"
    bl_label = "Browse Unreal Directory"
    
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    
    def execute(self, context):
        scene = context.scene
        item = scene.custom_whitelist_objects[scene.custom_whitelist_index]
        # Get the path relative to the Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        rel_path = os.path.relpath(self.directory, content_dir)
        # Normalize path separators to forward slashes
        item.unreal_directory = rel_path.replace('\\', '/')
        return {'FINISHED'}
    
    def invoke(self, context, event):
        scene = context.scene
        item = scene.custom_whitelist_objects[scene.custom_whitelist_index]
        # Start browsing from Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        if not os.path.exists(content_dir):
            os.makedirs(content_dir)
        
        # Convert forward slashes to system separators for file browsing
        item_dir = item.unreal_directory.replace('/', os.sep) if item.unreal_directory else ""
        start_path = os.path.join(content_dir, item_dir) if item_dir else content_dir
        self.directory = start_path if os.path.exists(start_path) else content_dir
        
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

# Register the classes
def register():
    bpy.utils.register_class(Custom_WhitelistProperties)
    bpy.utils.register_class(Custom_OT_WhitelistAdd)
    bpy.utils.register_class(Custom_OT_WhitelistRemove)
    bpy.utils.register_class(Custom_OT_ClearWhitelist_Unique)
    bpy.utils.register_class(Custom_OT_SetAllFBX_Unique)
    bpy.utils.register_class(Custom_OT_SetAllGLB_Unique)
    bpy.utils.register_class(Custom_OT_SelectItem)
    bpy.utils.register_class(Custom_UL_WhitelistItems)
    bpy.utils.register_class(Custom_OT_Export)
    bpy.utils.register_class(Custom_OT_DeleteKeyframes)
    bpy.utils.register_class(Custom_PT_CustomPanel)
    bpy.utils.register_class(Custom_OT_DeleteAllActions)
    bpy.utils.register_class(CUSTOM_OT_BrowseUnrealDirMesh)
    
    bpy.types.Scene.custom_whitelist_objects = CollectionProperty(type=Custom_WhitelistProperties)
    bpy.types.Scene.custom_whitelist_index = IntProperty()
    bpy.types.Scene.custom_export_filename = StringProperty(default="RenameMe")
    bpy.types.Scene.custom_export_directory = StringProperty(default="Meshes/")  # New directory property
    bpy.types.Scene.custom_export_separate_objects = BoolProperty(default=False)  # Added checkbox property
    bpy.types.Scene.custom_export_format = EnumProperty(
        name="Export Format",
        description="Choose the format to export",
        items=[
            ('FBX', "FBX", "Export as FBX"),
            ('GLB', "GLB", "Export as GLB")
        ],
        default='FBX'
    )
    bpy.types.Scene.custom_base_path = StringProperty(default="Meshes/")  # New base path property

# Unregister the classes
def unregister():
    bpy.utils.unregister_class(Custom_WhitelistProperties)
    bpy.utils.unregister_class(Custom_OT_WhitelistAdd)
    bpy.utils.unregister_class(Custom_OT_WhitelistRemove)
    bpy.utils.unregister_class(Custom_OT_ClearWhitelist_Unique)
    bpy.utils.unregister_class(Custom_OT_SetAllFBX_Unique)
    bpy.utils.unregister_class(Custom_OT_SetAllGLB_Unique)
    bpy.utils.unregister_class(Custom_OT_SelectItem)
    bpy.utils.unregister_class(Custom_UL_WhitelistItems)
    bpy.utils.unregister_class(Custom_OT_Export)
    bpy.utils.unregister_class(Custom_OT_DeleteKeyframes)
    bpy.utils.unregister_class(Custom_PT_CustomPanel)
    bpy.utils.unregister_class(Custom_OT_DeleteAllActions)
    bpy.utils.unregister_class(CUSTOM_OT_BrowseUnrealDirMesh)
     
    del bpy.types.Scene.custom_whitelist_objects
    del bpy.types.Scene.custom_whitelist_index
    del bpy.types.Scene.custom_export_filename
    del bpy.types.Scene.custom_export_directory  # Remove the new directory property
    del bpy.types.Scene.custom_export_separate_objects
    del bpy.types.Scene.custom_export_format
    del bpy.types.Scene.custom_base_path  # Remove the base path property

if __name__ == "__main__":
    register()