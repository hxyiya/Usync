import bpy
import json
import os

# Global dictionary to store original materials before override
original_materials = {}

def get_collection_hierarchy(obj):
    """
    Returns the collection hierarchy path of the object.
    """
    def traverse_collection(collection, hierarchy):
        if collection:
            hierarchy.append(collection.name)
            parent_collections = [c for c in bpy.data.collections if collection in c.children.values()]
            if parent_collections:
                traverse_collection(parent_collections[0], hierarchy)

    collections = obj.users_collection
    collection_hierarchy = []

    for collection in collections:
        hierarchy = []
        traverse_collection(collection, hierarchy)
        collection_hierarchy.append(hierarchy[::-1])

    return collection_hierarchy

def rename_asset_name_to_object_name(self, context):
    for obj in bpy.context.selected_objects:
        if "assetName" in obj.keys():
            obj["assetName"] = obj.name

def rename_to_mesh_data_name(self, context):
    for obj in bpy.context.selected_objects:
        if obj.type == 'MESH':
            obj.name = obj.data.name

def toggle_material_override(self, context):
    """
    This function is called when the override_material_toggle property is changed.
    If toggled on, it overrides all objects with the chosen material.
    If toggled off, it restores the original materials.
    """
    scene = context.scene
    override_on = scene.override_material_toggle
    override_mat = scene.override_material

    if override_on:
        if override_mat is None:
            self.report({'WARNING'}, "No material selected for override.")
            scene.override_material_toggle = False
            return

        # Clear previous records
        original_materials.clear()

        # For all mesh objects in the scene
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and not obj.is_library_indirect:  # Skip linked objects
                # Store original materials
                original_materials[obj.name] = [m for m in obj.data.materials]

                # Replace the materials in each slot with the override material
                for i in range(len(obj.data.materials)):
                    obj.data.materials[i] = override_mat

    else:
        # If disabling override, restore original materials
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.name in original_materials and not obj.is_library_indirect:
                # Restore the materials
                current_count = len(obj.data.materials)
                original_count = len(original_materials[obj.name])

                # If needed, adjust the number of material slots to match the original
                while len(obj.data.materials) < original_count:
                    obj.data.materials.append(None)
                while len(obj.data.materials) > original_count:
                    obj.data.materials.pop()

                for i, mat in enumerate(original_materials[obj.name]):
                    obj.data.materials[i] = mat

        # Clear the dictionary once done
        original_materials.clear()

def update_override_material(self, context):
    scene = context.scene
    new_mat = scene.override_material
    # If override is currently on and we have a valid material
    if scene.override_material_toggle and new_mat is not None:
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.name in original_materials and not obj.is_library_indirect:
                for i in range(len(obj.data.materials)):
                    obj.data.materials[i] = new_mat

# Define the operator to change rotation type
class OBJECT_OT_change_rotation_type(bpy.types.Operator):
    bl_idname = "object.change_rotation_type"
    bl_label = "Change Rotation Type"
    
    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        for obj in selected_objects:
            obj.rotation_mode = 'XYZ'
        return {'FINISHED'}

class ExportJsonPanel(bpy.types.Panel):
    bl_label = "Unreal Sync"
    bl_idname = "OBJECT_PT_export_json_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Usync'

    def draw(self, context):
        layout = self.layout

        # Export JSON Box
        box = layout.box()
        row = box.row()
        row.label(text="Export Level JSON", icon="EXPORT")
        row = layout.row()
        row.prop(context.scene, "export_json_name", text="Map Name")
        row = layout.row()
        row.prop(context.scene, "export_materials", text="Export Materials")
        row = layout.row()
        row.operator("object.export_json", text="Export Level JSON", icon="EXPORT")

        # Add Properties Box
        box = layout.box()
        row = box.row()
        row.label(text="Add Properties to objects", icon="OBJECT_DATA")
        row = layout.row()
        row.operator("object.add_custom_properties", text="Add Asset Name for Export")

        # Apply Asset Name Box
        box = layout.box()
        row = box.row()
        row.label(text="Edit Asset Name", icon="FILE_TEXT")
        row = layout.row()
        row.prop(context.scene, "new_asset_name", text="New Name")
        row = layout.row()
        row.operator("object.apply_asset_name", text="Apply Asset Name")

        row = layout.row()
        row.operator("object.add_sm_prefix", text="Add SM_ Prefix")
        row.operator("object.add_bp_prefix", text="Add BP_ Prefix")

        # Fix Assets Box
        box = layout.box()
        row = box.row()
        row.label(text="Fix Assets", icon="MODIFIER")

        row = layout.row()
        row.operator("object.rename_asset_name_to_object_name", text="Obj Name -> assetName Var")

        row = layout.row()
        row.operator("object.rename_to_object_name", text="Obj Name -> MeshData Name")

        row = layout.row()
        row.operator("object.rename_to_mesh_data_name", text="MeshData Name -> Obj Name")

        # Rotation Type
        layout = self.layout
        layout.operator("object.change_rotation_type", text="Change to XYZ Euler")

        # Clean & Delete UCX
        row = layout.row()
        row.operator("object.clean_custom_properties", text="Clean Custom Properties")
        row = layout.row()
        row.operator("object.delete_ucx_objects", text="Delete UCX_ Objects")

        # Repair Mesh Data
        row = layout.row()
        row.operator("object.repair_mesh_data", text="Repair MeshData of Duplicate")

        # Set Variable Export
        box = layout.box()
        row = box.row()
        row.label(text="Set Variable Export", icon="TEXT")

        row = layout.row()
        row.operator("object.set_level_export_true", text="Export True")
        row.operator("object.set_level_export_false", text="Export False")

        # Object Display
        box = layout.box()
        row = box.row()
        row.label(text="Object Display", icon="LONGDISPLAY")

        row = layout.row()
        row.operator("object.set_viewport_display_texture", text="Solid")
        row.operator("object.set_viewport_display_wire", text="Wire")

        # Material Scene Override
        box = layout.box()
        row = box.row()
        row.label(text="Material Scene Override", icon='MATERIAL_DATA')
        row = box.row()
        row.prop(context.scene, "override_material", text="Override Material")
        row = box.row()
        row.prop(context.scene, "override_material_toggle", text="Enable Override")


class OBJECT_OT_RenameAssetNameToObject(bpy.types.Operator):
    bl_label = "Rename AssetName to Object Name"
    bl_idname = "object.rename_asset_name_to_object_name"

    def execute(self, context):
        rename_asset_name_to_object_name(self, context)
        return {'FINISHED'}


class OBJECT_OT_AddCustomProperties(bpy.types.Operator):
    bl_idname = "object.add_custom_properties"
    bl_label = "Add Custom Properties"

    def execute(self, context):
        for obj in bpy.context.selected_objects:
            obj["levelExport"] = 1
            obj["assetName"] = obj.data.name
        self.report({'INFO'}, "Custom properties added to selected objects with assetName set to object name")
        return {'FINISHED'}


class OBJECT_OT_ApplyAssetName(bpy.types.Operator):
    bl_idname = "object.apply_asset_name"
    bl_label = "Apply Asset Name"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        asset_name = context.scene.new_asset_name
        for obj in selected_objects:
            obj["assetName"] = asset_name

        self.report({'INFO'}, "Asset name updated for selected objects")
        return {'FINISHED'}


class OBJECT_OT_SetLevelExportTrue(bpy.types.Operator):
    bl_idname = "object.set_level_export_true"
    bl_label = "Set Level Export True"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        for obj in selected_objects:
            if "assetName" in obj.keys():
                obj["levelExport"] = 1

        self.report({'INFO'}, "levelExport set to True for applicable objects")
        return {'FINISHED'}


class OBJECT_OT_SetLevelExportFalse(bpy.types.Operator):
    bl_idname = "object.set_level_export_false"
    bl_label = "Set Level Export False"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        for obj in selected_objects:
            if "assetName" in obj.keys():
                obj["levelExport"] = 0

        self.report({'INFO'}, "levelExport set to False for applicable objects")
        return {'FINISHED'}


class OBJECT_OT_SetViewportDisplayTexture(bpy.types.Operator):
    bl_idname = "object.set_viewport_display_texture"
    bl_label = "Set Viewport Display to Texture"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        for obj in selected_objects:
            if obj.type == 'MESH':
                obj.display_type = 'TEXTURED'

        self.report({'INFO'}, "Viewport display set to Texture for selected meshes")
        return {'FINISHED'}


class OBJECT_OT_SetViewportDisplayWire(bpy.types.Operator):
    bl_idname = "object.set_viewport_display_wire"
    bl_label = "Set Viewport Display to Wire"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        for obj in selected_objects:
            if obj.type == 'MESH':
                obj.display_type = 'WIRE'

        self.report({'INFO'}, "Viewport display set to Wire for selected meshes")
        return {'FINISHED'}


######################################################################################Export JSON

def export_to_json(directory, filename):
    filepath = os.path.join(directory, filename)
    objects_with_attribute = [obj for obj in bpy.data.objects if obj.get("levelExport")]
    export_materials = bpy.context.scene.export_materials  # Get lzy the checkbox state

    data = {"Objects": []}

    # Collect the data for the JSON
    for obj in objects_with_attribute:
        if obj.parent:
            world_matrix = obj.parent.matrix_world @ obj.matrix_local
        else:
            world_matrix = obj.matrix_world

        location = world_matrix.translation
        rotation = world_matrix.to_euler()
        scale = world_matrix.to_scale()

        asset = {
            "sceneName": obj.name,
            "assetName": obj.get("assetName"),
            "Collections": [collection for hierarchy in get_collection_hierarchy(obj) for collection in hierarchy],
            "Transform": {
                "Location": {
                    "x": location.x,
                    "y": location.y,
                    "z": location.z
                },
                "Rotation": {
                    "x": rotation.x,
                    "y": rotation.y,
                    "z": rotation.z
                },
                "Scale": {
                    "x": scale.x,
                    "y": scale.y,
                    "z": scale.z
                }
            }
        }

        # Only add materials if the checkbox is checked
        if export_materials and obj.type == 'MESH':
            materials = []
            for mat_slot in obj.material_slots:
                if mat_slot.material:
                    materials.append(mat_slot.material.name)
                else:
                    materials.append("None")
            asset["Materials"] = materials

        data["Objects"].append(asset)

    with open(filepath, "w") as file:
        json.dump(data, file, indent=4)

class OBJECT_OT_ExportJson(bpy.types.Operator):
    bl_idname = "object.export_json"
    bl_label = "Export JSON"

    def execute(self, context):
        base_directory = bpy.path.abspath(context.scene.unreal_directory)
        additional_directory = "usync/usync_json"
        directory = os.path.join(base_directory, additional_directory)

        if not os.path.exists(directory):
            os.makedirs(directory)

        filename = context.scene.export_json_name
        if not filename.endswith(".json"):
            filename += ".json"

        export_to_json(directory, filename)
        self.report({'INFO'}, "JSON file exported successfully")
        return {'FINISHED'}

######################################################################################Export JSON End

class OBJECT_OT_RenameToObjectName(bpy.types.Operator):
    bl_idname = "object.rename_to_object_name"
    bl_label = "Rename MeshData name to Obj Name"
    
    def execute(self, context):
        for obj in bpy.context.selected_objects:
            if obj.type == 'MESH':
                obj.data.name = obj.name
        return {'FINISHED'}

class OBJECT_OT_RenameToMeshDataName(bpy.types.Operator):
    bl_label = "Rename Selected Objects"
    bl_idname = "object.rename_to_mesh_data_name"
    
    def execute(self, context):
        rename_to_mesh_data_name(self, context)
        return {'FINISHED'}
    
class OBJECT_OT_AddSMPrefix(bpy.types.Operator):
    bl_idname = "object.add_sm_prefix"
    bl_label = "Add SM_ Prefix"

    def execute(self, context):
        for obj in bpy.context.selected_objects:
            if "assetName" in obj.keys() and not obj["assetName"].startswith("SM_"):
                obj["assetName"] = "SM_" + obj["assetName"]
        self.report({'INFO'}, "SM_ prefix added to selected objects")
        return {'FINISHED'}

class OBJECT_OT_AddBPPrefix(bpy.types.Operator):
    bl_idname = "object.add_bp_prefix"
    bl_label = "Add BP_ Prefix"

    def execute(self, context):
        for obj in bpy.context.selected_objects:
            if "assetName" in obj.keys() and not obj["assetName"].startswith("BP_"):
                obj["assetName"] = "BP_" + obj["assetName"]
        self.report({'INFO'}, "BP_ prefix added to selected objects")
        return {'FINISHED'}

class RepairMeshDataOperator(bpy.types.Operator):
    """Repair Mesh Data of Duplicated Objects"""
    bl_idname = "object.repair_mesh_data"
    bl_label = "Repair Mesh Data"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = context.selected_objects
        
        for obj in selected_objects:
            self.report({'INFO'}, f"Processing: {obj.name}")
            original_name_parts = obj.name.split('.')
            base_name = original_name_parts[0]
            self.report({'INFO'}, f"Derived original name: {base_name}")

            if base_name in bpy.data.objects:
                original_obj = bpy.data.objects[base_name]
                obj.data = original_obj.data
                self.report({'INFO'}, f"Successfully repaired: {obj.name}")
            else:
                self.report({'WARNING'}, f"Original object {base_name} not found.")
        
        return {'FINISHED'}
    
class OBJECT_OT_CleanCustomProperties(bpy.types.Operator):
    bl_idname = "object.clean_custom_properties"
    bl_label = "Clean Custom Properties"

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        if len(selected_objects) == 0:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        for obj in selected_objects:
            keys_to_remove = [k for k in obj.keys() if k not in {"assetName", "levelExport"}]
            for key in keys_to_remove:
                del obj[key]

        self.report({'INFO'}, "Custom properties cleaned for selected objects")
        return {'FINISHED'}

class OBJECT_OT_DeleteUCXObjects(bpy.types.Operator):
    bl_idname = "object.delete_ucx_objects"
    bl_label = "Delete UCX_ Objects"

    def execute(self, context):
        ucx_objects = [obj for obj in bpy.data.objects if obj.name.startswith("UCX_")]

        if len(ucx_objects) == 0:
            self.report({'INFO'}, "No objects with prefix 'UCX_' found")
            return {'CANCELLED'}

        for obj in ucx_objects:
            bpy.data.objects.remove(obj, do_unlink=True)

        self.report({'INFO'}, f"Deleted {len(ucx_objects)} objects with prefix 'UCX_'")
        return {'FINISHED'}

def pre_save_handler(dummy):
    scene = bpy.context.scene
    if scene.override_material_toggle:
        # If override is on, turn it off before saving
        scene.override_material_toggle = False

def post_save_handler(dummy):
    scene = bpy.context.scene
    if original_materials:
        # If there are original materials stored, it means override was on
        # Turn override back on after saving
        scene.override_material_toggle = True

def register():
    bpy.utils.register_class(OBJECT_OT_RenameAssetNameToObject)
    bpy.utils.register_class(ExportJsonPanel)
    bpy.utils.register_class(OBJECT_OT_AddCustomProperties)
    bpy.utils.register_class(OBJECT_OT_ExportJson)
    bpy.utils.register_class(OBJECT_OT_ApplyAssetName)
    bpy.utils.register_class(OBJECT_OT_SetLevelExportTrue)
    bpy.utils.register_class(OBJECT_OT_SetLevelExportFalse)
    bpy.utils.register_class(OBJECT_OT_SetViewportDisplayTexture)
    bpy.utils.register_class(OBJECT_OT_SetViewportDisplayWire)
    bpy.utils.register_class(OBJECT_OT_RenameToMeshDataName)
    bpy.utils.register_class(OBJECT_OT_change_rotation_type)
    bpy.utils.register_class(OBJECT_OT_AddSMPrefix)
    bpy.utils.register_class(OBJECT_OT_AddBPPrefix)
    bpy.utils.register_class(OBJECT_OT_RenameToObjectName)
    bpy.utils.register_class(RepairMeshDataOperator)
    bpy.utils.register_class(OBJECT_OT_CleanCustomProperties)
    bpy.utils.register_class(OBJECT_OT_DeleteUCXObjects)

    bpy.types.Scene.export_json_directory = bpy.props.StringProperty(
        name="Export Directory",
        subtype='DIR_PATH',
        default="//",
        description="Specify the directory for the JSON file",
        maxlen=1024,
        options={'HIDDEN'},
    )
    bpy.types.Scene.export_json_name = bpy.props.StringProperty(
        name="JSON File Name",
        default="mapName",
        description="Specify the JSON file name",
        maxlen=1024,
        options={'HIDDEN'},
    )
    bpy.types.Scene.new_asset_name = bpy.props.StringProperty(
        name="New Asset Name",
        default="",
        description="Enter the new asset name",
        maxlen=1024
    )
    # Add override material properties
    bpy.types.Scene.override_material = bpy.props.PointerProperty(
        name="Override Material",
        type=bpy.types.Material,
        update=update_override_material
    )
    bpy.types.Scene.override_material_toggle = bpy.props.BoolProperty(
        name="Enable Override",
        default=False,
        update=toggle_material_override
    )
    bpy.types.Scene.export_materials = bpy.props.BoolProperty(
        name="Export Materials",
        description="Include material information in the JSON export",
        default=False
    )

    # Register the save handlers
    bpy.app.handlers.save_pre.append(pre_save_handler)
    bpy.app.handlers.save_post.append(post_save_handler)

def unregister():
    bpy.utils.unregister_class(OBJECT_OT_RenameAssetNameToObject)
    bpy.utils.unregister_class(ExportJsonPanel)
    bpy.utils.unregister_class(OBJECT_OT_AddCustomProperties)
    bpy.utils.unregister_class(OBJECT_OT_ExportJson)
    bpy.utils.unregister_class(OBJECT_OT_ApplyAssetName)
    bpy.utils.unregister_class(OBJECT_OT_SetLevelExportTrue)
    bpy.utils.unregister_class(OBJECT_OT_SetLevelExportFalse)
    bpy.utils.unregister_class(OBJECT_OT_SetViewportDisplayTexture)
    bpy.utils.unregister_class(OBJECT_OT_SetViewportDisplayWire)
    bpy.utils.unregister_class(OBJECT_OT_RenameToMeshDataName)
    bpy.utils.unregister_class(OBJECT_OT_change_rotation_type)
    bpy.utils.unregister_class(OBJECT_OT_AddSMPrefix)
    bpy.utils.unregister_class(OBJECT_OT_AddBPPrefix)
    bpy.utils.unregister_class(OBJECT_OT_RenameToObjectName)
    bpy.utils.unregister_class(RepairMeshDataOperator)
    bpy.utils.unregister_class(OBJECT_OT_CleanCustomProperties)
    bpy.utils.unregister_class(OBJECT_OT_DeleteUCXObjects)

    del bpy.types.Scene.export_json_directory
    del bpy.types.Scene.export_json_name
    del bpy.types.Scene.new_asset_name
    del bpy.types.Scene.override_material
    del bpy.types.Scene.override_material_toggle
    del bpy.types.Scene.export_materials

    # Unregister the save handlers
    bpy.app.handlers.save_pre.remove(pre_save_handler)
    bpy.app.handlers.save_post.remove(post_save_handler)

if __name__ == "__main__":
    register()
