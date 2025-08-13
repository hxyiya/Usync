import bpy
import json
import os

# Define a property to hold each item from the JSON files
class JSONItem(bpy.types.PropertyGroup):
    name: bpy.props.StringProperty(name="Item Name")
    json_path: bpy.props.StringProperty(name="JSON Path")  # Added json_path property

# Common function to load JSON and display items
def load_json_file(context, json_path):
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r') as json_file:
                data = json.load(json_file)
            
            # Clear the existing collection items
            context.scene.json_items.clear()

            # Add each JSON entry (just the filename) to the collection property
            for entry in data.keys():
                item = context.scene.json_items.add()
                item.name = entry
                item.json_path = json_path  # Set the json_path for each item

            return "JSON file contents loaded and displayed."
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
            return f"Error decoding JSON: {e}"
    else:
        return f"File not found: {json_path}"

# Operator to load Mesh Items
class LoadJSONAndDisplayOperator(bpy.types.Operator):
    bl_idname = "object.load_json_and_display"
    bl_label = "Load Mesh Items"

    def execute(self, context):
        # Access the unreal_directory and specify the file path
        unreal_directory = context.scene.unreal_directory
        json_path = os.path.join(unreal_directory, "usync", "usync_meshes", "assetImportList.json")

        result = load_json_file(context, json_path)
        self.report({'INFO'}, result)
        return {'FINISHED'}

# Operator to load Character Items
class LoadCharacterAndDisplayOperator(bpy.types.Operator):
    bl_idname = "object.load_character_and_display"
    bl_label = "Load Character Items"

    def execute(self, context):
        # Access the unreal_directory and specify the file path
        unreal_directory = context.scene.unreal_directory
        json_path = os.path.join(unreal_directory, "usync", "usync_armature", "armatureImportList.json")

        result = load_json_file(context, json_path)
        self.report({'INFO'}, result)
        return {'FINISHED'}

# Operator to load Animation Items
class LoadAnimationAndDisplayOperator(bpy.types.Operator):
    bl_idname = "object.load_animation_and_display"
    bl_label = "Load Animation Items"

    def execute(self, context):
        # Access the unreal_directory and specify the file path
        unreal_directory = context.scene.unreal_directory
        json_path = os.path.join(unreal_directory, "usync", "usync_animation", "animationImportList.json")

        result = load_json_file(context, json_path)
        self.report({'INFO'}, result)
        return {'FINISHED'}

# Operator to load Cache Items
class LoadCacheAndDisplayOperator(bpy.types.Operator):
    bl_idname = "object.load_cache_and_display"
    bl_label = "Load Cache Items"

    def execute(self, context):
        # Access the unreal_directory and specify the file path
        unreal_directory = context.scene.unreal_directory
        json_path = os.path.join(unreal_directory, "usync", "usync_cache", "cacheImportList.json")

        result = load_json_file(context, json_path)
        self.report({'INFO'}, result)
        return {'FINISHED'}
    
# clear button
class ClearJSONItemsOperator(bpy.types.Operator):
    bl_idname = "object.clear_json_items"
    bl_label = "Clear List"

    def execute(self, context):
        context.scene.json_items.clear()
        self.report({'INFO'}, "Item list cleared.")
        return {'FINISHED'}

# Operator to delete an entry and associated files
class DeleteFBXEntryOperator(bpy.types.Operator):
    bl_idname = "object.delete_fbx_entry"
    bl_label = "Delete Entry"

    entry_name: bpy.props.StringProperty()
    json_path: bpy.props.StringProperty()  # Added json_path property

    def execute(self, context):
        import os
        # Remove the item from the collection
        items = context.scene.json_items
        item_to_remove = None
        for idx, item in enumerate(items):
            if item.name == self.entry_name:
                item_to_remove = idx
                break

        if item_to_remove is not None:
            items.remove(item_to_remove)
            # Now, remove the entry from the JSON file
            json_path = self.json_path
            if os.path.exists(json_path):
                try:
                    with open(json_path, 'r') as json_file:
                        data = json.load(json_file)
                    # Remove the entry
                    if self.entry_name in data:
                        del data[self.entry_name]
                        # Write back the updated data to the JSON file
                        with open(json_path, 'w') as json_file:
                            json.dump(data, json_file, indent=4)
                        self.report({'INFO'}, f"Deleted item from JSON: {self.entry_name}")
                    else:
                        self.report({'WARNING'}, f"Item not found in JSON: {self.entry_name}")
                except Exception as e:
                    self.report({'ERROR'}, f"Failed to delete from JSON: {e}")
            else:
                self.report({'ERROR'}, f"JSON file not found: {json_path}")

            # Delete associated files
            try:
                # Get the directory where the files are located
                json_dir = os.path.dirname(json_path)
                # Construct the file paths
                # Remove any extension from entry_name to get base name
                base_name = os.path.splitext(self.entry_name)[0]
                # Define the possible extensions of files to delete
                extensions = ['.fbx', '.json', '.glb', '.abc']
                for ext in extensions:
                    file_name = base_name + ext
                    # Check in the same directory
                    file_path = os.path.join(json_dir, file_name)
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        self.report({'INFO'}, f"Deleted file: {file_path}")
                    else:
                        # If not found, check in the expected subdirectories
                        # Assuming files are in a subdirectory like 'files'
                        subdirs = ['', 'files', 'cache']
                        found = False
                        for subdir in subdirs:
                            file_path = os.path.join(json_dir, subdir, file_name)
                            if os.path.exists(file_path):
                                os.remove(file_path)
                                self.report({'INFO'}, f"Deleted file: {file_path}")
                                found = True
                                break
                        if not found:
                            self.report({'WARNING'}, f"File not found: {file_name}")
            except Exception as e:
                self.report({'ERROR'}, f"Failed to delete files: {e}")

            # Additional deletion for character items
            # Check if the json_path corresponds to the character items
            if os.path.basename(json_path) == "armatureImportList.json":
                # Path to skeleton_paths.json
                skeleton_json_path = os.path.join(os.path.dirname(json_path), "skeleton_paths.json")
                if os.path.exists(skeleton_json_path):
                    try:
                        with open(skeleton_json_path, 'r') as skeleton_file:
                            skeleton_data = json.load(skeleton_file)

                        # Extract base name without extension
                        entry_name_base = os.path.splitext(self.entry_name)[0]

                        # Find and remove the entry in the "skeletons" list
                        skeletons = skeleton_data.get("skeletons", [])
                        initial_length = len(skeletons)

                        # New list excluding the entry with the matching key
                        skeletons = [
                            s for s in skeletons
                            if entry_name_base != next(iter(s.keys()))
                        ]
                        final_length = len(skeletons)

                        if final_length < initial_length:
                            skeleton_data["skeletons"] = skeletons
                            # Write back the updated data to skeleton_paths.json
                            with open(skeleton_json_path, 'w') as skeleton_file:
                                json.dump(skeleton_data, skeleton_file, indent=4)
                            self.report({'INFO'}, f"Deleted entry from skeleton_paths.json: {entry_name_base}")
                        else:
                            self.report({'WARNING'}, f"Entry not found in skeleton_paths.json: {entry_name_base}")
                    except Exception as e:
                        self.report({'ERROR'}, f"Failed to update skeleton_paths.json: {e}")
                else:
                    self.report({'ERROR'}, f"skeleton_paths.json not found at: {skeleton_json_path}")

        else:
            self.report({'WARNING'}, f"Item not found: {self.entry_name}")

        return {'FINISHED'}

# Panel to display the list of JSON items and buttons to load different lists
class DisplayJSONPanel(bpy.types.Panel):
    bl_label = "Display Unreal Assets"
    bl_idname = "OBJECT_PT_display_json_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout

        # Buttons to load various JSON files
        row = layout.row()
        row.operator("object.load_json_and_display", text="Load Mesh Items")
        
        row = layout.row()
        row.operator("object.load_character_and_display", text="Load Character Items")
        
        row = layout.row()
        row.operator("object.load_animation_and_display", text="Load Animation Items")

        row = layout.row()
        row.operator("object.load_cache_and_display", text="Load Cache Items")

        # New button to clear the list
        row = layout.row()
        row.operator("object.clear_json_items", text="Clear List")

        # List the items dynamically in the panel
        if context.scene.json_items:
            layout.label(text="Loaded Items:")
            for item in context.scene.json_items:
                row = layout.row()
                row.label(text=item.name)
                op = row.operator("object.delete_fbx_entry", text="Delete")
                op.entry_name = item.name
                op.json_path = item.json_path  # Pass json_path to the operator
        else:
            layout.label(text="No items loaded.")

# Registering classes
def register():
    bpy.utils.register_class(JSONItem)
    bpy.utils.register_class(LoadJSONAndDisplayOperator)
    bpy.utils.register_class(LoadCharacterAndDisplayOperator)
    bpy.utils.register_class(LoadAnimationAndDisplayOperator)
    bpy.utils.register_class(LoadCacheAndDisplayOperator)
    bpy.utils.register_class(ClearJSONItemsOperator)  # Register the new operator
    bpy.utils.register_class(DeleteFBXEntryOperator)
    bpy.utils.register_class(DisplayJSONPanel)

    # Register a collection property to store JSON items
    bpy.types.Scene.json_items = bpy.props.CollectionProperty(type=JSONItem)
    # Ensure that unreal_directory is defined
    bpy.types.Scene.unreal_directory = bpy.props.StringProperty(
        name="Unreal Directory",
        default="C:/Path/To/UnrealDirectory"  # Change this default path to your actual path
    )

def unregister():
    bpy.utils.unregister_class(JSONItem)
    bpy.utils.unregister_class(LoadJSONAndDisplayOperator)
    bpy.utils.unregister_class(LoadCharacterAndDisplayOperator)
    bpy.utils.unregister_class(LoadAnimationAndDisplayOperator)
    bpy.utils.unregister_class(LoadCacheAndDisplayOperator)
    bpy.utils.unregister_class(ClearJSONItemsOperator)  # Unregister the new operator
    bpy.utils.unregister_class(DeleteFBXEntryOperator)
    bpy.utils.unregister_class(DisplayJSONPanel)

    del bpy.types.Scene.json_items
    del bpy.types.Scene.unreal_directory

if __name__ == "__main__":
    register()