import bpy
import os
import subprocess  # Add this import at the top

# Function to convert to absolute path
def update_unreal_directory(self, context):
    relative_path = self.unreal_directory
    absolute_path = os.path.abspath(bpy.path.abspath(relative_path))
    self["unreal_directory"] = absolute_path

# Operator to browse and set the directory
class BrowseFolderOperator(bpy.types.Operator):
    bl_idname = "object.browse_folder"
    bl_label = "Browse Folder"
    
    directory: bpy.props.StringProperty(subtype='DIR_PATH')
    
    def execute(self, context):
        context.scene.unreal_directory = os.path.abspath(bpy.path.abspath(self.directory))
        return {'FINISHED'}
    
    def invoke(self, context, event):
        # Set the initial directory to the existing unreal_directory if it exists
        if context.scene.unreal_directory and os.path.isdir(os.path.abspath(bpy.path.abspath(context.scene.unreal_directory))):
            self.directory = os.path.abspath(bpy.path.abspath(context.scene.unreal_directory))
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

# Add this new operator class
class RevealFolderOperator(bpy.types.Operator):
    bl_idname = "object.reveal_folder"
    bl_label = "Reveal Folder"
    
    def execute(self, context):
        path = os.path.abspath(bpy.path.abspath(context.scene.unreal_directory))
        
        if not os.path.exists(path):
            self.report({'ERROR'}, "Directory does not exist")
            return {'CANCELLED'}
            
        # Open folder based on OS
        if os.name == 'nt':  # Windows
            os.startfile(path)
        elif os.name == 'posix':  # macOS and Linux
            if os.path.exists('/usr/bin/xdg-open'):  # Linux
                subprocess.Popen(['xdg-open', path])
            else:  # macOS
                subprocess.Popen(['open', path])
                
        return {'FINISHED'}

# The panel class you provided
class ExportJsonPanel(bpy.types.Panel):
    bl_label = "USync Main"
    bl_idname = "OBJECT_PT_export_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout

        box = layout.box()

        # First Row: Export Level JSON
        row = box.row()
        row.label(text="Export Options", icon="EXPORT")

        # Second Row: Export Level JSON
        row = box.row()
        row.operator("object.export_json", text="Export Level JSON", icon="EXPORT")

        # Third Row: Export Mesh
        row = box.row()
        row.operator("object.custom_export", text="Export Mesh", icon="MESH_MONKEY")

        # Fourth Row: Export Character
        row = box.row()
        row.operator("object.custom_export_armature_mesh", text="Export Character", icon="BONE_DATA")

        # Fifth Row: Export Animation
        row = box.row()
        row.operator("object.custom_export_armature_anim", text="Export Animation", icon="ARMATURE_DATA")

        # Sixth Row: Export Geometry Cache
        row = box.row()
        row.operator("object.custom_export_geometry_cache", text="Export Geometry Cache", icon="MESH_DATA")

        box = layout.box()
        row = box.row()
        row.label(text="Current Map Name")

        row = layout.row()
        row.prop(context.scene, "export_json_name", text="Map Name")

        box = layout.box()
        row = box.row()
        row.label(text="Unreal Project Directory - Project Root")

        row = layout.row()
        row.prop(context.scene, "unreal_directory", text="")
        row = layout.row()
        # Add both buttons in the same row
        row.operator("object.browse_folder", text="Browse Folder", icon="FILE_FOLDER")
        row.operator("object.reveal_folder", text="Reveal Folder", icon="FILEBROWSER")

        box = layout.box()
        row = box.row()
        row.label(text="Add Properties to objects", icon="OBJECT_DATA")

        row = layout.row()
        row.operator("object.add_custom_properties", text="Add Asset Name for Export")

        box = layout.box()
        row = box.row()
        row.label(text="Set Variable Export", icon="TEXT")

        row = layout.row()
        row.operator("object.set_level_export_true", text="Export True")
        row.operator("object.set_level_export_false", text="Export False")

        box = layout.box()
        row = box.row()
        row.label(text="Object Display", icon="LONGDISPLAY")

        row = layout.row()
        row.operator("object.set_viewport_display_texture", text="Solid")
        row.operator("object.set_viewport_display_wire", text="Wire")

class ExportJsonOperator(bpy.types.Operator):
    bl_idname = "object.export_json"
    bl_label = "Export JSON"

    def execute(self, context):
        # Ensure the path is absolute
        unreal_directory = os.path.abspath(bpy.path.abspath(context.scene.unreal_directory))
        context.scene.unreal_directory = unreal_directory

        # Your export logic here

        return {'FINISHED'}

# Register and unregister functions
def register():
    bpy.utils.register_class(ExportJsonPanel)
    bpy.utils.register_class(ExportJsonOperator)
    bpy.utils.register_class(BrowseFolderOperator)
    bpy.utils.register_class(RevealFolderOperator)
    bpy.types.Scene.unreal_directory = bpy.props.StringProperty(
        name="Unreal Directory",
        subtype='DIR_PATH',
        default="//",
        description="Specify the Unreal Directory",
        maxlen=1024,
        options={'HIDDEN'},
        update=update_unreal_directory
    )

def unregister():
    bpy.utils.unregister_class(ExportJsonPanel)
    bpy.utils.unregister_class(ExportJsonOperator)
    bpy.utils.unregister_class(BrowseFolderOperator)
    bpy.utils.unregister_class(RevealFolderOperator)
    del bpy.types.Scene.unreal_directory

if __name__ == "__main__":
    register()
