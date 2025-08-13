"""
==================================================
               ██╗ ██████╗  ██████╗
               ██║██╔════╝ ██╔════╝
               ██║██║  ███║███████╗  
           ██  ██║██║   ██║╚════██║  
          ╚█████╔╝╚██████╔╝██████╔╝   
           ╚════╝  ╚═════╝ ╚═════╝  

             © 2025 James Guard Studios
==================================================
Description:
    Pipeline for syncing Blender to Unreal Engine 5.
    This script is designed to streamline the process of exporting Blender scenes to Unreal Engine 5,
    including mesh, armature, animation, and material data. It provides a comprehensive set of tools
    for managing assets, optimizing performance, and ensuring a smooth transition between the two
    environments.

Version:
    v1.3.5
--------------------------------------------------
Created by: James Guard
Date: January 22, 2025
==================================================
"""
import bpy
import os
from .zh.translations import unregister_translation_dict, register_translation_dict

bl_info = {
    "name"       : "USync",
    "author"     : "James Guard Studios",
    "version"    : (1, 3, 5),
    "blender"    : (4, 0, 0),
    "location"   : "View 3D> UI > Usync",
    "description": "Usync",
    "warning": "",
    "doc_url": "https://cgb3d.taobao.com",
    "tracker_url": "https://cgb3d.taobao.com",
    "category"   : "3D View",
    "preferences": {
        "collapse": ["JGS_PT_panel"],
    },
}

def register():
    from .usyncMain import register as  um_reg
    from .unrealSync import register as u_reg
    from .unrealTools import register as UT_reg
    from .snapping import register as s_reg
    from .unrealSnapMaster import register as USM_reg
    from .objectInfo import register as o_reg
    from .LevelDesign import register as l_reg
    from .physics import register as p_reg
    from .unrealGLBExport import register as UE_reg
    from .unrealGLBArmatureExport import register as UA_reg
    from .unrealAnimation import register as UANIM_reg
    from .unrealCacheExport import register as UCE_reg
    from .unrealAssetManage import register as UAM_reg
    from .contentInstall import register as CI_reg
    
    um_reg()
    u_reg()
    UT_reg()
    s_reg()
    USM_reg()
    o_reg()
    l_reg()
    p_reg()
    UE_reg()
    UA_reg()
    UANIM_reg()
    UCE_reg()
    UAM_reg()
    CI_reg()
    if bpy.context.preferences.view.use_translate_interface and bpy.context.preferences.view.language.startswith('zh'):
        register_translation_dict()

def unregister():
    from.usyncMain import unregister as um_unreg
    from .unrealSync import unregister as u_unreg
    from .unrealTools import unregister as UT_unreg
    from .snapping import unregister as s_unreg
    from .unrealSnapMaster import unregister as USM_reg
    from .objectInfo import unregister as o_unreg
    from .LevelDesign import unregister as l_unreg
    from .physics import unregister as p_unreg
    from .unrealGLBExport import unregister as UE_unreg
    from .unrealGLBArmatureExport import unregister as UA_unreg
    from .unrealAnimation import unregister as UANIM_unreg
    from .unrealCacheExport import unregister as UCE_unreg
    from .unrealAssetManage import unregister as UAM_unreg
    from .contentInstall import unregister as CI_unreg

    um_unreg()
    u_unreg()
    UT_unreg
    s_unreg()
    USM_unreg()
    o_unreg()
    l_unreg()
    p_unreg()
    UE_unreg()
    UA_unreg()
    UANIM_unreg()
    UCE_unreg()
    UAM_unreg()
    CI_unreg()
    unregister_translation_dict()
       
# if __name__ == "__main__":
#     register()