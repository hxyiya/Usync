import bpy
from bpy.types import (
    Panel,
    Operator,
    PropertyGroup
)

from bpy.props import (
    PointerProperty,
    BoolProperty,
    IntProperty,
    StringProperty
)

class JGS_Properties(PropertyGroup):
    apply_location:  BoolProperty(
        name="Location",
        description="Choose whether to apply transform for location",
        default=False
    )
    
    apply_rotation:  BoolProperty(
        name="Rotation",
        description="Choose whether to apply transform for rotation",
        default=True
    )
    
    apply_scale:  BoolProperty(
        name="Scale",
        description="Choose whether to apply transform for scale",
        default=True
    )
    
    x_start: IntProperty(
        name="x Start",
        default=0,
        min=0,
        description="Set the initial x position"
    )
    
    y_start: IntProperty(
        name="y Start",
        default=0,
        min=0,
        description="Set the initial y position"
    )
    
    spacing: IntProperty(
        name="Spacing",
        default=5,
        min=0,
        description="Set the spacing amount"
    )
    
    custom_name: StringProperty(
        name="Name",
        default="",
        description="Enter the name"
    )
    
    a_prefix: StringProperty(
        name="Prefix",
        default="",
        description="Enter the prefix to add"
    )
    
    a_suffix: StringProperty(
        name="Suffix",
        default="",
        description="Enter the suffix to add"
    )

    n_prefix: IntProperty(
        name="No of characters",
        default=0,
        min=0,
        description="Enter the number of characters to remove from the prefix"
    )

    n_suffix: IntProperty(
        name="No of characters",
        default=0,
        min=0,
        description="Enter the number of characters to remove from the suffix"
    )

class JGS_PT_panel(Panel):
    bl_idname = "JGS_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Usync"
    bl_label = "Unreal Tools"
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        jgsp = scene.jgs_probs
        
        box = layout.box()
        row = box.row()
        row.label(text='Apply', text_ctxt='label')
        
        layout1 = layout.column_flow(columns=3, align=True)
        col = layout1.column()
        col.prop(jgsp, 'apply_location')
        row = layout1.row()
        row.prop(jgsp, 'apply_rotation')
        row = layout1.row()
        row.prop(jgsp, 'apply_scale')
        
        layout2 = layout.column_flow(columns=2, align=True)
        col = layout2.column()
        col.operator("jgs.apply_transform", text='Apply Transform')
        row = layout2.row()
        row.operator("jgs.center_mesh", text='Center Mesh')   
        
        box = layout.box()
        row = box.row()
        row.label(text='Item Spacing', text_ctxt='label')
        layout3 = layout.column_flow(columns=3, align=True)
        col = layout3.column()
        col.prop(jgsp, 'x_start')
        row = layout3.row()
        row.prop(jgsp, 'y_start')
        row = layout3.row()
        row.prop(jgsp, 'spacing')
        
        layout = self.layout
        layout.operator("jgs.item_spacing", text='Item Spacing')
        
        box = layout.box()
        row = box.row()
        row.label(text='Round Up to Whole', text_ctxt='label')
        
        layout = self.layout
        layout.operator("jgs.round_up", text='Round Up')

        box = layout.box()
        row = box.row()
        row.label(text='Replace . with _', text_ctxt='label')

        layout = self.layout
        layout.operator("object.replace_periods", text='Replace Period')
        
        box = layout.box()
        row = box.row()
        row.label(text='Rename Batch', text_ctxt='label')
        
        layout = self.layout
        layout.prop(jgsp, 'custom_name')
        
        layout4 = layout.column_flow(columns=2, align=True)
        col = layout4.column()
        col.operator("jgs.rename_objects", text='Rename Objects')
        row = layout4.row()
        row.operator("jgs.rename_materials", text='Rename Materials')
        
        box = layout.box()
        row = box.row()
        row.label(text='Rename Child UCX', text_ctxt='label')
        
        layout = self.layout
        layout.operator("jgs.rename_child_ucx", text='Child to UCX')
        
        box = layout.box()
        row = box.row()
        row.label(text='Add Prefix/Suffix', text_ctxt='label')
        
        layout5 = layout.column_flow(columns=2, align=True)
        col = layout5.column()
        col.prop(jgsp, 'a_prefix')
        row = layout5.row()
        row.operator("jgs.add_prefix", text='Add Prefix')
        
        layout6 = layout.column_flow(columns=2, align=True)
        col = layout6.column()
        col.prop(jgsp, 'a_suffix')
        row = layout6.row()
        row.operator("jgs.add_suffix", text='Add Suffix')  

        # Add buttons for "SM_" and "BP_" prefix
        layout4 = layout.column_flow(columns=2, align=True)
        col = layout4.column()
        col.operator("jgs.add_prefix_sm", text="Add SM_ Prefix")
        row = layout4.row()
        row.operator("jgs.add_prefix_bp", text="Add BP_ Prefix")
        
        box = layout.box()
        row = box.row()
        row.label(text='Remove Prefix/Suffix', text_ctxt='label')
        
        layout5 = layout.column_flow(columns=2, align=True)
        col = layout5.column()
        col.prop(jgsp, 'n_prefix')
        row = layout5.row()
        row.operator("jgs.remove_prefix", text='Remove Prefix')
        
        layout6 = layout.column_flow(columns=2, align=True)
        col = layout6.column()
        col.prop(jgsp, 'n_suffix')
        row = layout6.row()
        row.operator("jgs.remove_suffix", text='Remove Suffix')

        # Add button for the new function
        box = layout.box()
        row = box.row()
        row.label(text='Custom Properties and Collection', text_ctxt='label')
        layout.operator("jgs.custom_props_and_collection", text="Apply and Organize")

class JGS_OT_apply_transform(Operator):
    """Apply transform for selected objects"""
    bl_idname = "jgs.apply_transform"
    bl_label = "Apply Transform"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Loop through the selected objects and apply their rotation and scale
        for obj in selected_objects:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.transform_apply(
                location=jgsp.apply_location,
                rotation=jgsp.apply_rotation,
                scale=jgsp.apply_scale
            )
        return {'FINISHED'}

class JGS_OT_center_mesh(Operator):
    """Center the selected mesh type objects"""
    bl_idname = "jgs.center_mesh"
    bl_label = "Center Mesh"
    bl_options = {"REGISTER", "UNDO"}   
    
    def execute(self, context):
        # Get selected objects
        selected_objects = bpy.context.selected_objects

        # Loop through each selected object
        for obj in selected_objects:
            if obj.type == 'MESH':
                # Set the origin to the center of the geometry
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
                
                bpy.ops.object.location_clear(clear_delta=False)
                
                mx = obj.matrix_world
                minz = min((mx @ v.co)[2] for v in obj.data.vertices)
                mx.translation.z -= minz

                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        
        return {'FINISHED'}
    
class JGS_OT_item_spacing(Operator):
    """Item spacing from set value"""
    bl_idname = "jgs.item_spacing"
    bl_label = "Item Spacing"
    bl_options = {"REGISTER", "UNDO"}
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        
        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Set the initial x position
        x_startPos = jgsp.x_start
        y_startPos = jgsp.y_start

        # Set the spacing amount
        spacing = jgsp.spacing

        # Loop through each selected object
        for obj in selected_objects:
            # Set the new x position
            obj.location.x = x_startPos
            obj.location.y = y_startPos
            obj.location.z = 0
            # Add the spacing to the x position
            x_startPos += spacing
        return {'FINISHED'}
            
class JGS_OT_round_up(Operator):
    """Snap their location to the nearest whole number"""
    bl_idname = "jgs.round_up"
    bl_label = "Round Up"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Loop through the selected objects and snap their location to the nearest whole number
        for obj in selected_objects:
            obj.location.x = round(obj.location.x)
            obj.location.y = round(obj.location.y)
            obj.location.z = round(obj.location.z)
            
        return {'FINISHED'}
    
class JGS_OT_rename_objects(Operator):
    """Rename the selected objects with entered text"""
    bl_idname = "jgs.rename_objects"
    bl_label = "Rename Objects"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs

        # Get the active selection
        selection = bpy.context.selected_objects

        if len(selection) == 1:
            # If only one object is selected, no numeric suffix
            selection[0].name = jgsp.custom_name
        else:
            # If multiple objects are selected, append an incrementing number
            for i, obj in enumerate(selection, start=1):
                obj.name = f"{jgsp.custom_name}{i}"
            
        return {'FINISHED'}

class JGS_OT_rename_materials(Operator):
    """Rename the materials of selected objects with object name"""
    bl_idname = "jgs.rename_materials"
    bl_label = "Rename Materials"
    bl_options = {"REGISTER", "UNDO"} 

    def execute(self, context):
        selected_objects = bpy.context.selected_objects
        
        # 1. Remove all materials from each selected object efficiently.
        for obj in selected_objects:
            # Directly clear all material slots at once, no need to loop or call operators
            if obj.data.materials:
                obj.data.materials.clear()
        
        # 2. After clearing materials from all objects, now clean up unused materials once.
        # Make a list first because removing data in a loop while iterating can be problematic
        mats_to_remove = [mat for mat in bpy.data.materials if not mat.users]
        for mat in mats_to_remove:
            bpy.data.materials.remove(mat)
        
        # 3. Create and assign a new material for each object after cleanup.
        for obj in selected_objects:
            new_mat = bpy.data.materials.new(name=f"{obj.name}_mat")
            obj.data.materials.append(new_mat)
        
        return {'FINISHED'}
    
class JGS_OT_rename_child_ucx(Operator):
    """Rename the name of the child object with parent object's name and add "UCX_" to the beginning"""
    bl_idname = "jgs.rename_child_ucx"
    bl_label = "Child to UCX"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        # Get the selected objects
        selected_objs = bpy.context.selected_objects

        # Loop through the selected objects
        for parent_obj in selected_objs:

            # Copy the parent object's name and add "UCX_" to the beginning
            new_name = "UCX_" + parent_obj.name

            # Loop through the parent's children and rename them
            for child_obj in parent_obj.children:
                child_obj.name = new_name
                child_obj.display_type = 'WIRE'
                # bpy.context.object.display_type = 'WIRE'

            # Confirm that the children were renamed
            print("Renamed children of", parent_obj.name)

        # Notify the user that the script has finished
        print("Script finished.")
            
        return {'FINISHED'}

class JGS_OT_add_prefix(Operator):
    """Add prefix to name of the selected objects"""
    bl_idname = "jgs.add_prefix"
    bl_label = "Add Prefix"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Define the prefix to add
        prefix = jgsp.a_prefix

        # Loop through the selected objects and add the prefix to their names
        for obj in selected_objects:
            obj.name = prefix + obj.name
            
        return {'FINISHED'}
    
class JGS_OT_add_suffix(Operator):
    """Add suffix to name of the selected objects"""
    bl_idname = "jgs.add_suffix"
    bl_label = "Add Suffix"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Define the suffix to add
        suffix = jgsp.a_suffix

        # Loop through the selected objects and add the suffix to their names
        for obj in selected_objects:
            obj.name += suffix
            
        return {'FINISHED'}

class JGS_OT_add_prefix_sm(Operator):
    """Add 'SM_' prefix to name of the selected objects"""
    bl_idname = "jgs.add_prefix_sm"
    bl_label = "Add 'SM_' Prefix"
    bl_options = {"REGISTER", "UNDO"} 

    def execute(self, context):
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Define the prefix to add
        prefix = "SM_"

        # Loop through the selected objects and add the prefix to their names if not already present
        for obj in selected_objects:
            if not obj.name.startswith(prefix):
                obj.name = prefix + obj.name
                
        return {'FINISHED'}

class JGS_OT_add_prefix_bp(Operator):
    """Add 'BP_' prefix to name of the selected objects"""
    bl_idname = "jgs.add_prefix_bp"
    bl_label = "Add 'BP_' Prefix"
    bl_options = {"REGISTER", "UNDO"} 

    def execute(self, context):
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Define the prefix to add
        prefix = "BP_"

        # Loop through the selected objects and add the prefix to their names if not already present
        for obj in selected_objects:
            if not obj.name.startswith(prefix):
                obj.name = prefix + obj.name
                
        return {'FINISHED'}
        
class JGS_OT_remove_prefix(Operator):
    """Remove prefix to name of the selected objects"""
    bl_idname = "jgs.remove_prefix"
    bl_label = "Remove Prefix"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        # Define the number of characters to remove from the prefix
        n = jgsp.n_prefix

        # Get the selected objects
        selected_objects = bpy.context.selected_objects

        # Loop through the selected objects and remove the prefix from their names
        for obj in selected_objects:
            obj.name = obj.name[n:]

        # Print a message to confirm that the prefix has been removed
        print("Prefix removed from selected objects.")
            
        return {'FINISHED'}
    
class JGS_OT_remove_suffix(Operator):
    """Remove suffix to name of the selected objects"""
    bl_idname = "jgs.remove_suffix"
    bl_label = "Remove Suffix"
    bl_options = {"REGISTER", "UNDO"} 
    
    def execute(self, context):
        scene = context.scene
        jgsp = scene.jgs_probs
        # Get the currently selected objects
        selected_objects = bpy.context.selected_objects

        # Define the number of characters to remove
        num_chars = jgsp.n_suffix

        # Loop through the selected objects and remove the specified number of characters from the end of their names
        for obj in selected_objects:
            if len(obj.name) > num_chars:
                obj.name = obj.name[:-num_chars]
    
        return {'FINISHED'}

class JGS_OT_custom_props_and_collection(Operator):
    """Add custom properties, organize in collection, and set instance offset"""
    bl_idname = "jgs.custom_props_and_collection"
    bl_label = "Apply Custom Props and Organize"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        selected_objects = bpy.context.selected_objects

        for obj in selected_objects:
            # Add custom properties
            obj["levelExport"] = 1
            obj["assetName"] = obj.name
            self.report({'INFO'}, "Custom properties added to selected objects with assetName set to object name")

            # Create a new collection named after the object
            new_collection = bpy.data.collections.new(name=obj.name)
            bpy.context.scene.collection.children.link(new_collection)

            # Move the object to the new collection
            for collection in obj.users_collection:
                collection.objects.unlink(obj)
            new_collection.objects.link(obj)

            # Set the instance offset of the collection
            new_collection.instance_offset = obj.location

        return {'FINISHED'}

class ReplacePeriodsOperator(bpy.types.Operator):
    """Replace periods with underscores in the names of Blender data objects"""
    bl_idname = "object.replace_periods"
    bl_label = "Replace Periods"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        self.replace_periods_in_name(bpy.data.objects)
        self.replace_periods_in_name(bpy.data.materials)
        self.replace_periods_in_name(bpy.data.meshes)
        
        for armature in bpy.data.armatures:
            if '.' in armature.name:
                new_name = armature.name.replace('.', '_')
                armature.name = new_name
                self.report({'INFO'}, f'Renamed armature {armature.name} to {new_name}')
        
        self.report({'INFO'}, "All periods have been replaced with underscores.")
        return {'FINISHED'}
    
    def replace_periods_in_name(self, data):
        """Replace periods with underscores in the names of Blender data objects."""
        for item in data:
            if '.' in item.name:
                new_name = item.name.replace('.', '_')
                item.name = new_name
                self.report({'INFO'}, f'Renamed {item.name} to {new_name}')
                   
classes = (
    JGS_Properties,
    JGS_OT_apply_transform,
    JGS_OT_center_mesh,
    JGS_OT_item_spacing,
    JGS_OT_round_up,
    JGS_OT_rename_objects,
    JGS_OT_rename_materials,
    JGS_OT_rename_child_ucx,
    JGS_OT_add_prefix,
    JGS_OT_add_suffix,
    JGS_OT_add_prefix_sm,
    JGS_OT_add_prefix_bp,
    JGS_OT_remove_prefix,
    JGS_OT_remove_suffix,
    JGS_OT_custom_props_and_collection,
    JGS_PT_panel
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.jgs_probs = PointerProperty(type=JGS_Properties)
    bpy.utils.register_class(ReplacePeriodsOperator)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.jgs_probs
    bpy.utils.unregister_class(ReplacePeriodsOperator)

if __name__ == "__main__":
    register()
