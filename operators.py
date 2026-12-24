import bpy

from . import sync


class SYNC_OT_action_timeline(bpy.types.Operator):
    bl_idname = "sync.action_timeline"
    bl_label = "Sync Timeline to Action"
    bl_description = "Sync the scene frame range to the active object's current Action"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return getattr(context, "scene", None) is not None

    def execute(self, context):
        result = sync.sync_scene_timeline(
            context.scene,
            view_layer=getattr(context, "view_layer", None),
            force=True,
            respect_enabled=False,
        )
        if result is None:
            self.report({'INFO'}, "Active object has no Action to sync")
            return {'CANCELLED'}

        action_name, start, end = result
        self.report({'INFO'}, f"Synced timeline to '{action_name}' ({start}-{end})")
        return {'FINISHED'}


def register():
    bpy.utils.register_class(SYNC_OT_action_timeline)


def unregister():
    bpy.utils.unregister_class(SYNC_OT_action_timeline)
