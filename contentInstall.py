import bpy
import os
import shutil
import webbrowser
from bpy.props import StringProperty, EnumProperty

def get_addon_directory():
    return os.path.dirname(os.path.realpath(__file__))

class USync_PT_Panel(bpy.types.Panel):
    bl_label = "USync Project Installer"
    bl_idname = "USYNC_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.prop(scene, "usync_version")
        
        box = layout.box()
        row = box.row()
        row.label(text="Unreal Project - Project Root")
        
        layout.prop(scene, "usync_destination")

        row = layout.row()
        row.operator("usync.install", text="Install")

        # Add Asset Library box and button
        box = layout.box()
        row = box.row()
        row.label(text="Asset Library")
        row = layout.row()
        row.operator("usync.setup_asset_library", text="Setup USync Library", icon='ASSET_MANAGER')

        box = layout.box()
        row = box.row()
        row.label(text="Documentation")

        row = layout.row()
        row.operator("usync.open_link", text="Documentation")

class USync_OT_Install(bpy.types.Operator):
    bl_label = "Install"
    bl_idname = "usync.install"

    def execute(self, context):
        version = context.scene.usync_version
        addon_dir = get_addon_directory()
        src = os.path.join(addon_dir, "USync_unrealContent", f"usyncFiles_{version}")
        dst = bpy.path.abspath(context.scene.usync_destination)
        
        # Ensure source directory exists
        if not os.path.exists(src):
            self.report({'ERROR'}, f"Content for Unreal {version} not found in addon.")
            return {'CANCELLED'}
        
        if dst:
            # Remove previous installation directories
            dirs_to_remove = [
                os.path.join(dst, "usync"),
                os.path.join(dst, "Content", "Editor", "UnrealSync"),
                os.path.join(dst, "Content", "USync")
            ]
            
            for dir_path in dirs_to_remove:
                if os.path.exists(dir_path):
                    try:
                        shutil.rmtree(dir_path)
                        self.report({'INFO'}, f"Removed: {dir_path}")
                    except Exception as e:
                        self.report({'ERROR'}, f"Failed to remove {dir_path}: {e}")
                        return {'CANCELLED'}
            
            # Remove any existing version txt files
            for ver in ["5.1", "5.2", "5.3", "5.4", "5.5"]:
                txt_file = os.path.join(dst, f"USync_{ver}_Root.txt")
                if os.path.exists(txt_file):
                    try:
                        os.remove(txt_file)
                        self.report({'INFO'}, f"Removed: {txt_file}")
                    except Exception as e:
                        self.report({'ERROR'}, f"Failed to remove {txt_file}: {e}")
                        return {'CANCELLED'}
            
            # Copy new files
            self.copy_files(src, dst)
        else:
            self.report({'ERROR'}, "Destination directory not set.")
        return {'FINISHED'}

    def copy_files(self, src, dst):
        try:
            if not os.path.exists(dst):
                os.makedirs(dst)
            for item in os.listdir(src):
                s = os.path.join(src, item)
                d = os.path.join(dst, item)
                if os.path.isdir(s):
                    if os.path.exists(d):
                        self.copy_files(s, d)  # Recursively copy directory content
                    else:
                        shutil.copytree(s, d, False, None)
                else:
                    if not os.path.exists(d):
                        shutil.copy2(s, d)
            self.report({'INFO'}, f"Files successfully copied to {dst}")
        except Exception as e:
            self.report({'ERROR'}, f"Error: {e}")

class USync_OT_OpenLink(bpy.types.Operator):
    bl_label = "Open Documentation"
    bl_idname = "usync.open_link"

    def execute(self, context):
        addon_dir = get_addon_directory()
        doc_path = os.path.join(addon_dir, "USyncWiki", "index.html")
        
        file_uri = 'file:///' + doc_path.replace('\\', '/').replace(' ', '%20')
        
        if os.path.exists(doc_path):
            webbrowser.open(file_uri)
            self.report({'INFO'}, "Opening local documentation")
        else:
            self.report({'ERROR'}, "Documentation not found in USyncWiki folder")
            return {'CANCELLED'}
        
        return {'FINISHED'}

class USync_OT_SetupAssetLibrary(bpy.types.Operator):
    bl_label = "Setup Asset Library"
    bl_idname = "usync.setup_asset_library"
    
    def execute(self, context):
        addon_dir = get_addon_directory()
        lib_path = os.path.join(addon_dir, "USyncLib")
        
        if not os.path.exists(lib_path):
            self.report({'ERROR'}, "USyncLib folder not found in addon directory")
            return {'CANCELLED'}
            
        # Get preferences
        preferences = context.preferences
        asset_libs = preferences.filepaths.asset_libraries
        
        # Check if USync library already exists
        usync_lib = next((lib for lib in asset_libs if lib.name == "USync"), None)
        
        if not usync_lib:
            # Create new library
            usync_lib = asset_libs.new()
            usync_lib.name = "USync"
            
        # Set the path
        usync_lib.path = lib_path
        
        self.report({'INFO'}, "USync Asset Library has been set up")
        return {'FINISHED'}

def register():
    bpy.utils.register_class(USync_PT_Panel)
    bpy.utils.register_class(USync_OT_Install)
    bpy.utils.register_class(USync_OT_OpenLink)
    bpy.utils.register_class(USync_OT_SetupAssetLibrary)
    bpy.types.Scene.usync_version = EnumProperty(
        name="Unreal Version",
        description="Select version to install",
        items=[
            ("5.1", "5.1 (Legacy)", ""),
            ("5.2", "5.2 (Legacy)", ""),
            ("5.3", "5.3 (Legacy)", ""),
            ("5.4", "5.4", ""),
            ("5.5", "5.5", "")
        ],
        default="5.5"
    )
    bpy.types.Scene.usync_destination = StringProperty(
        name="",
        description="Select destination folder",
        subtype='DIR_PATH'
    )

def unregister():
    bpy.utils.unregister_class(USync_PT_Panel)
    bpy.utils.unregister_class(USync_OT_Install)
    bpy.utils.unregister_class(USync_OT_OpenLink)
    bpy.utils.unregister_class(USync_OT_SetupAssetLibrary)
    del bpy.types.Scene.usync_version
    del bpy.types.Scene.usync_destination

if __name__ == "__main__":
    register()
