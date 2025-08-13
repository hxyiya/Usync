import bpy
import os
import json
from bpy.props import (
    StringProperty, 
    CollectionProperty, 
    PointerProperty, 
    IntProperty, 
    BoolProperty, 
    EnumProperty,
    FloatProperty,  # <-- ADDED
)


# -----------------------
# Property Groups
# -----------------------

class Custom_GroupObject(bpy.types.PropertyGroup):
    object: PointerProperty(type=bpy.types.Object)


class Custom_ExportGroup(bpy.types.PropertyGroup):
    name: StringProperty(name="Group Name", default="Group")
    group_objects: CollectionProperty(type=Custom_GroupObject)
    group_objects_index: IntProperty(default=-1)
    
    # File type (ABC or GLB)
    file_type: EnumProperty(
        name="File Type",
        items=[('ABC', 'ABC', 'Export as ABC'), ('GLB', 'GLB', 'Export as GLB')],
        default='ABC'
    )
    file_name: StringProperty(name="File Name", default="Cache")
    unreal_dir: StringProperty(name="Unreal Directory", default="Caches/")
    export_enabled: BoolProperty(name="Export this Group", default=True)

    # Global Scale specifically for ABC exports
    global_scale: FloatProperty(                      # <-- ADDED
        name="Global Scale",
        description="Global scale for Alembic export",
        default=1.0
    )

    # Add new property for baking animations
    export_bake_animation: BoolProperty(
        name="Bake Animation",
        description="Bake animation (needed for constraints)",
        default=False
    )

    # Add new property for using current frame range
    use_frame_range: BoolProperty(
        name="Use Frame Range",
        description="Export animation using scene's frame range",
        default=False
    )

    # Add animation mode enum property
    animation_mode: EnumProperty(
        name="Animation Mode",
        description="Choose how animations should be exported",
        items=[
            ('ACTIONS', "All Actions", "Export all actions"),
            ('ACTIVE_ACTIONS', "Active Actions", "Export only active actions"),
            ('BROADCAST', "Broadcast", "Export broadcast animations"),
            ('NLA_TRACKS', "NLA Tracks", "Export NLA track animations"),
            ('SCENE', "Scene", "Export scene animation")
        ],
        default='ACTIVE_ACTIONS'
    )


# -----------------------
# UI Lists
# -----------------------

class CUSTOM_UL_Groups(bpy.types.UIList):
    # Draw each group in the first list
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        # item is a Custom_ExportGroup
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            row = layout.row(align=True)
            # Checkbox for enabling/disabling export
            row.prop(item, "export_enabled", text="")
            # Group name displayed here
            row.prop(item, "name", text="", emboss=False, icon='OUTLINER_COLLECTION')
        elif self.layout_type == 'GRID':
            layout.alignment = 'CENTER'
            layout.prop(item, "export_enabled", text="")
            layout.label(text=item.name)


class CUSTOM_UL_GroupObjects(bpy.types.UIList):
    # Draw each object in the selected group
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if item.object:
            row = layout.row()
            row.label(text=item.object.name, icon='MESH_DATA')
            row.operator("object.custom_select_group_object", text="", icon='RESTRICT_SELECT_OFF').index = index


# -----------------------
# Operators
# -----------------------

class CUSTOM_OT_AddGroup(bpy.types.Operator):
    bl_idname = "object.custom_add_group"
    bl_label = "Add Group"
    
    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups.add()
        group.name = f"Group_{len(scene.custom_export_groups)}"
        # Set the unreal_dir to use the base path when creating a new group
        group.unreal_dir = scene.custom_base_path_cache
        scene.custom_export_groups_index = len(scene.custom_export_groups) - 1
        self.report({'INFO'}, "New group added")
        return {'FINISHED'}


class CUSTOM_OT_RemoveGroup(bpy.types.Operator):
    bl_idname = "object.custom_remove_group"
    bl_label = "Remove Group"

    @classmethod
    def poll(cls, context):
        scene = context.scene
        return scene.custom_export_groups and 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups)

    def execute(self, context):
        scene = context.scene
        scene.custom_export_groups.remove(scene.custom_export_groups_index)
        scene.custom_export_groups_index = min(max(0, scene.custom_export_groups_index - 1), len(scene.custom_export_groups) - 1)
        self.report({'INFO'}, "Group removed")
        return {'FINISHED'}


class CUSTOM_OT_ClearAllGroups(bpy.types.Operator):
    bl_idname = "object.custom_clear_all_groups"
    bl_label = "Clear All Groups"

    def execute(self, context):
        scene = context.scene
        scene.custom_export_groups.clear()
        scene.custom_export_groups_index = -1
        self.report({'INFO'}, "All groups cleared")
        return {'FINISHED'}


class CUSTOM_OT_AddObjectsToGroup(bpy.types.Operator):
    bl_idname = "object.custom_add_objects_to_group"
    bl_label = "Add Selected Objects to Group"
    
    @classmethod
    def poll(cls, context):
        scene = context.scene
        return scene.custom_export_groups and 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups)

    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        selected_objects = [obj for obj in bpy.context.selected_objects if obj.type == 'MESH']

        if selected_objects:
            existing_objects = {item.object for item in group.group_objects}
            added_count = 0

            for obj in selected_objects:
                if obj not in existing_objects:
                    new_item = group.group_objects.add()
                    new_item.object = obj
                    added_count += 1

            if added_count:
                group.group_objects_index = len(group.group_objects) - 1
                self.report({'INFO'}, f"Added {added_count} object(s) to group '{group.name}'")
            else:
                self.report({'INFO'}, "No new objects added; selected objects are already in the group")
        else:
            self.report({'INFO'}, "No selected objects to add to group")

        return {'FINISHED'}


class CUSTOM_OT_RemoveObjectFromGroup(bpy.types.Operator):
    bl_idname = "object.custom_remove_object_from_group"
    bl_label = "Remove Object from Group"

    @classmethod
    def poll(cls, context):
        scene = context.scene
        if scene.custom_export_groups and 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups):
            group = scene.custom_export_groups[scene.custom_export_groups_index]
            return 0 <= group.group_objects_index < len(group.group_objects)
        return False

    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        index = group.group_objects_index
        group.group_objects.remove(index)
        group.group_objects_index = min(max(0, index - 1), len(group.group_objects) - 1)
        self.report({'INFO'}, "Object removed from group")
        return {'FINISHED'}


class CUSTOM_OT_ClearGroupObjects(bpy.types.Operator):
    bl_idname = "object.custom_clear_group_objects"
    bl_label = "Clear All Objects in Group"

    @classmethod
    def poll(cls, context):
        scene = context.scene
        return scene.custom_export_groups and 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups)

    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        group.group_objects.clear()
        group.group_objects_index = -1
        self.report({'INFO'}, "Cleared all objects from the group")
        return {'FINISHED'}


class CUSTOM_OT_SelectGroupObject(bpy.types.Operator):
    bl_idname = "object.custom_select_group_object"
    bl_label = "Select Object in Group"
    index: IntProperty()

    def execute(self, context):
        scene = context.scene
        if 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups):
            group = scene.custom_export_groups[scene.custom_export_groups_index]
            if 0 <= self.index < len(group.group_objects):
                obj = group.group_objects[self.index].object
                if obj:
                    bpy.ops.object.select_all(action='DESELECT')
                    obj.select_set(True)
                    context.view_layer.objects.active = obj
                else:
                    self.report({'WARNING'}, "Object not found")
            else:
                self.report({'WARNING'}, "Invalid index for object selection")
        return {'FINISHED'}


class CUSTOM_OT_AppendGroupNameToUnrealDir(bpy.types.Operator):
    bl_idname = "object.custom_append_group_name_to_unreal_dir"
    bl_label = "Append Group Name to Unreal Dir"
    bl_description = "Append this group's name to the Unreal Directory path"

    @classmethod
    def poll(cls, context):
        scene = context.scene
        if scene.custom_export_groups and 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups):
            return True
        return False

    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        # Ensure a clean path join
        group.unreal_dir = group.unreal_dir.rstrip('/\\') + '/' + group.name
        self.report({'INFO'}, f"Appended '{group.name}' to unreal dir")
        return {'FINISHED'}


class CUSTOM_OT_ExportGeometryCache(bpy.types.Operator):
    bl_idname = "object.custom_export_geometry_cache"
    bl_label = "Export Geometry Cache"

    def execute(self, context):
        scene = context.scene
        export_as_single_file = scene.export_as_single_file
        export_as_glb = scene.export_as_glb
        single_export_file_name = scene.single_export_file_name
        unreal_directory = bpy.path.abspath(scene.unreal_directory)
        additional_directory = "usync/usync_cache"
        full_export_directory = os.path.join(unreal_directory, additional_directory)

        if not os.path.exists(full_export_directory):
            os.makedirs(full_export_directory)

        # Gather all objects if single file export
        if export_as_single_file:
            # Collect all objects from all groups that are export_enabled
            all_objects = []
            for grp in scene.custom_export_groups:
                if grp.export_enabled:
                    for gobj in grp.group_objects:
                        if gobj.object and gobj.object.name in bpy.context.view_layer.objects:
                            all_objects.append(gobj.object.name)

            if not all_objects:
                self.report({'ERROR'}, "No objects in enabled groups to export")
                return {'CANCELLED'}

            if bpy.context.object and bpy.context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')

            # Deselect all objects
            bpy.ops.object.select_all(action='DESELECT')
            for obj_name in all_objects:
                bpy.data.objects[obj_name].select_set(True)

            if export_as_glb:
                # Export to GLB
                export_path = os.path.join(full_export_directory, single_export_file_name + ".glb")
                bpy.ops.export_scene.gltf(
                    filepath=export_path,
                    export_format='GLB',
                    use_selection=True,
                    export_apply=True,
                    export_animations=True,
                    export_animation_mode=scene.custom_export_groups[scene.custom_export_groups_index].animation_mode,
                    export_materials='EXPORT',
                    export_bake_animation=scene.custom_export_groups[scene.custom_export_groups_index].export_bake_animation,
                    export_optimize_animation_size=False,
                    export_frame_range=scene.custom_export_groups[scene.custom_export_groups_index].use_frame_range
                )
            else:
                # Export to ABC
                export_path = os.path.join(full_export_directory, single_export_file_name + ".abc")
                bpy.ops.wm.alembic_export(
                    filepath=export_path,
                    start=scene.frame_start,
                    end=scene.frame_end,
                    selected=True,

                    # Evaluate at render levels so it uses the render-level subdivision
                    evaluation_mode='RENDER',

                    # Make it match single-file:
                    visible_objects_only=False,  # or True if you prefer
                    apply_subdiv=True,
                    subdiv_schema=False,
                    flatten=False,

                    # Geometry checkboxes
                    uvs=True,
                    normals=True,
                    vcolors=False,
                    face_sets=True,
                    triangulate=False
                )

            # Export JSON data (for single file)
            json_data = {
                "directory": scene.custom_base_path_cache,
                "start_frame": scene.frame_start,
                "end_frame": scene.frame_end
            }
            json_file_path = os.path.join(full_export_directory, single_export_file_name + ".json")
            with open(json_file_path, 'w') as json_file:
                json.dump(json_data, json_file, indent=4)

            # Deselect all after export
            bpy.ops.object.select_all(action='DESELECT')
            self.report({'INFO'}, "All objects exported to single file successfully")

        else:
            # Export each enabled group separately
            if bpy.context.object and bpy.context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')

            any_exported = False
            for grp in scene.custom_export_groups:
                if not grp.export_enabled:
                    # Skip disabled groups
                    continue

                # Collect objects for this group
                group_objects = [gobj.object for gobj in grp.group_objects if gobj.object and gobj.object.name in bpy.context.view_layer.objects]
                if not group_objects:
                    # Skip empty groups or no valid objects
                    continue

                # Select group objects
                bpy.ops.object.select_all(action='DESELECT')
                for obj in group_objects:
                    obj.select_set(True)
                if bpy.ops.object.mode_set.poll():
                    bpy.ops.object.mode_set(mode='OBJECT')

                # Determine export path and format
                file_ext = ".glb" if grp.file_type == 'GLB' else ".abc"
                export_path = os.path.join(full_export_directory, grp.file_name + file_ext)

                if grp.file_type == 'GLB':
                    bpy.ops.export_scene.gltf(
                        filepath=export_path,
                        export_format='GLB',
                        use_selection=True,
                        export_apply=True,
                        export_animations=True,
                        export_animation_mode=grp.animation_mode,
                        export_materials='EXPORT',
                        export_bake_animation=grp.export_bake_animation,
                        export_optimize_animation_size=False,
                        export_frame_range=grp.use_frame_range
                    )
                else:
                    # Use the group's global_scale when exporting to ABC
                    bpy.ops.wm.alembic_export(
                        filepath=export_path,
                        start=scene.frame_start,
                        end=scene.frame_end,
                        selected=True,
                        global_scale=grp.global_scale,  # <-- ADDED
                        uvs=True,
                        normals=True,
                        vcolors=False,
                        apply_subdiv=False,
                        flatten=False,
                        visible_objects_only=True,
                        face_sets=True,
                        triangulate=False
                    )

                # Deselect after export
                bpy.ops.object.select_all(action='DESELECT')

                # Write JSON for this group
                json_data = {
                    "directory": grp.unreal_dir,
                    "start_frame": scene.frame_start,
                    "end_frame": scene.frame_end
                }
                json_file_path = os.path.join(full_export_directory, grp.file_name + ".json")
                with open(json_file_path, 'w') as json_file:
                    json.dump(json_data, json_file, indent=4)

                any_exported = True

            if any_exported:
                self.report({'INFO'}, "Groups exported successfully")
            else:
                self.report({'ERROR'}, "No objects found in any enabled group to export")

        return {'FINISHED'}


class CUSTOM_OT_BrowseUnrealDir(bpy.types.Operator):
    bl_idname = "object.custom_browse_unreal_dir"
    bl_label = "Browse Unreal Directory"
    
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    
    def execute(self, context):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        # Get the path relative to the Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        rel_path = os.path.relpath(self.directory, content_dir)
        # Normalize path separators to forward slashes
        group.unreal_dir = rel_path.replace('\\', '/')
        return {'FINISHED'}
    
    def invoke(self, context, event):
        scene = context.scene
        group = scene.custom_export_groups[scene.custom_export_groups_index]
        # Start browsing from Content directory
        content_dir = os.path.join(scene.unreal_directory, "Content")
        if not os.path.exists(content_dir):
            os.makedirs(content_dir)
        
        # If group.unreal_dir exists, combine it with content_dir
        # Convert forward slashes to system separators for file browsing
        group_dir = group.unreal_dir.replace('/', os.sep) if group.unreal_dir else ""
        start_path = os.path.join(content_dir, group_dir) if group_dir else content_dir
        self.directory = start_path if os.path.exists(start_path) else content_dir
        
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


# -----------------------
# Panel
# -----------------------

class Custom_PT_GeometryCacheExport(bpy.types.Panel):
    bl_label = "Unreal Cache Export"
    bl_idname = "PT_UnrealGeometryCacheExport"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.operator("object.custom_export_geometry_cache", text="Export Geometry Cache", icon="MESH_DATA")
        layout.prop(scene, "custom_base_path_cache", text="Base Path")

        layout.label(text="Groups")
        row = layout.row()
        row.template_list("CUSTOM_UL_Groups", "", scene, "custom_export_groups", scene, "custom_export_groups_index")

        col = row.column(align=True)
        col.operator("object.custom_add_group", icon='ADD', text="")
        col.operator("object.custom_remove_group", icon='REMOVE', text="")

        layout.operator("object.custom_clear_all_groups", text="Clear All Groups", icon="X")

        # If a group is selected, show its objects and settings
        if 0 <= scene.custom_export_groups_index < len(scene.custom_export_groups):
            group = scene.custom_export_groups[scene.custom_export_groups_index]

            layout.label(text=f"Objects in {group.name}")
            row = layout.row()
            row.template_list("CUSTOM_UL_GroupObjects", "", group, "group_objects", group, "group_objects_index")

            col = row.column(align=True)
            col.operator("object.custom_add_objects_to_group", icon='ADD', text="")
            col.operator("object.custom_remove_object_from_group", icon='REMOVE', text="")
            layout.operator("object.custom_clear_group_objects", text="Clear Objects in Group", icon="X")

            layout.label(text="Group Export Settings")
            layout.prop(group, "name", text="Group Name")  # Editable group name
            layout.prop(group, "file_type", text="File Type")
            layout.prop(group, "file_name", text="File Name")

            # Per-group Alembic global scale
            if group.file_type == 'ABC':
                layout.prop(group, "global_scale", text="Global Scale")  # <-- ADDED
            else:  # GLB
                layout.prop(group, "animation_mode", text="Animation Mode")
                layout.prop(group, "export_bake_animation", text="Bake Animation")
                layout.prop(group, "use_frame_range", text="Use Frame Range")

            # New button to append group name to unreal dir
            row = layout.row()
            row.operator("object.custom_append_group_name_to_unreal_dir", text="Append Group Name to Path", icon='PLUS')
            row = layout.row(align=True)
            row.prop(group, "unreal_dir", text="Unreal Dir")
            row.operator("object.custom_browse_unreal_dir", text="", icon='FILE_FOLDER')


# -----------------------
# Registration
# -----------------------

def register():
    bpy.utils.register_class(Custom_GroupObject)
    bpy.utils.register_class(Custom_ExportGroup)
    bpy.utils.register_class(CUSTOM_UL_Groups)
    bpy.utils.register_class(CUSTOM_UL_GroupObjects)
    bpy.utils.register_class(CUSTOM_OT_AddGroup)
    bpy.utils.register_class(CUSTOM_OT_RemoveGroup)
    bpy.utils.register_class(CUSTOM_OT_ClearAllGroups)
    bpy.utils.register_class(CUSTOM_OT_AddObjectsToGroup)
    bpy.utils.register_class(CUSTOM_OT_RemoveObjectFromGroup)
    bpy.utils.register_class(CUSTOM_OT_ClearGroupObjects)
    bpy.utils.register_class(CUSTOM_OT_SelectGroupObject)
    bpy.utils.register_class(CUSTOM_OT_AppendGroupNameToUnrealDir)
    bpy.utils.register_class(CUSTOM_OT_ExportGeometryCache)
    bpy.utils.register_class(CUSTOM_OT_BrowseUnrealDir)
    bpy.utils.register_class(Custom_PT_GeometryCacheExport)

    bpy.types.Scene.custom_export_groups = CollectionProperty(type=Custom_ExportGroup)
    bpy.types.Scene.custom_export_groups_index = IntProperty(default=-1)
    bpy.types.Scene.unreal_directory = StringProperty(subtype='DIR_PATH', default="//export")
    bpy.types.Scene.custom_base_path_cache = StringProperty(default="Caches/")  # Base path property
    bpy.types.Scene.export_as_single_file = BoolProperty(name="Export as Single File", default=False)
    bpy.types.Scene.single_export_file_name = StringProperty(name="Combined File Name", default="CombinedCache")
    bpy.types.Scene.export_as_glb = BoolProperty(name="Export as GLB", default=False)


def unregister():
    del bpy.types.Scene.custom_export_groups
    del bpy.types.Scene.custom_export_groups_index
    del bpy.types.Scene.unreal_directory
    del bpy.types.Scene.custom_base_path_cache
    del bpy.types.Scene.export_as_single_file
    del bpy.types.Scene.single_export_file_name
    del bpy.types.Scene.export_as_glb

    bpy.utils.unregister_class(Custom_PT_GeometryCacheExport)
    bpy.utils.unregister_class(CUSTOM_OT_ExportGeometryCache)
    bpy.utils.unregister_class(CUSTOM_OT_AppendGroupNameToUnrealDir)
    bpy.utils.unregister_class(CUSTOM_OT_SelectGroupObject)
    bpy.utils.unregister_class(CUSTOM_OT_ClearGroupObjects)
    bpy.utils.unregister_class(CUSTOM_OT_RemoveObjectFromGroup)
    bpy.utils.unregister_class(CUSTOM_OT_AddObjectsToGroup)
    bpy.utils.unregister_class(CUSTOM_OT_ClearAllGroups)
    bpy.utils.unregister_class(CUSTOM_OT_RemoveGroup)
    bpy.utils.unregister_class(CUSTOM_OT_AddGroup)
    bpy.utils.unregister_class(CUSTOM_UL_GroupObjects)
    bpy.utils.unregister_class(CUSTOM_UL_Groups)
    bpy.utils.unregister_class(Custom_ExportGroup)
    bpy.utils.unregister_class(Custom_GroupObject)
    bpy.utils.unregister_class(CUSTOM_OT_BrowseUnrealDir)


if __name__ == "__main__":
    register()
