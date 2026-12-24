import bpy

from . import sync


def _on_enabled_update(self, context):
    sync.reset_state()
    if self.enabled:
        scene = getattr(context, "scene", None)
        if scene is not None:
            sync.sync_scene_timeline(
                scene,
                view_layer=getattr(context, "view_layer", None),
                force=True,
                respect_enabled=True,
            )


class ActionTimelineSyncSettings(bpy.types.PropertyGroup):
    enabled: bpy.props.BoolProperty(
        name="Auto Sync",
        description="Automatically sync scene frame range to the active object's Action",
        default=True,
        update=_on_enabled_update,
    )
    jump_playhead: bpy.props.BoolProperty(
        name="Jump Playhead",
        description="Move the current frame to the Action's start frame when syncing",
        default=False,
    )


def register():
    bpy.utils.register_class(ActionTimelineSyncSettings)
    bpy.types.Scene.action_timeline_sync = bpy.props.PointerProperty(
        type=ActionTimelineSyncSettings
    )


def unregister():
    if hasattr(bpy.types.Scene, "action_timeline_sync"):
        del bpy.types.Scene.action_timeline_sync
    bpy.utils.unregister_class(ActionTimelineSyncSettings)
