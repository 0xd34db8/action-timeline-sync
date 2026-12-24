import bpy

from . import sync

_HEADER_NAMES = (
    "TIME_HT_editor_buttons",
    "DOPESHEET_HT_header",
    "NLA_HT_header",
)


class SYNC_PT_action_timeline_settings(bpy.types.Panel):
    bl_label = "Action Timeline Sync"
    bl_space_type = 'DOPESHEET_EDITOR'
    bl_region_type = 'HEADER'
    bl_ui_units_x = 10

    def draw(self, context):
        layout = self.layout
        scene = getattr(context, "scene", None)
        settings = getattr(scene, "action_timeline_sync", None) if scene is not None else None
        if settings is None:
            layout.label(text="Scene settings unavailable")
            return

        col = layout.column(align=False)
        col.prop(settings, "enabled")
        col.prop(settings, "jump_playhead")
        col.separator()
        col.operator("sync.action_timeline", text="Sync Now", icon='FILE_REFRESH')

        result = sync.get_active_action_range(
            scene,
            view_layer=getattr(context, "view_layer", None),
        )
        box = layout.box()
        if result is None:
            box.label(text="No active Action")
        else:
            action, _slot_handle, start, end = result
            box.label(text=action.name)
            box.label(text=f"Frames: {start} - {end}")


def draw_timeline_sync_controls(self, context):
    scene = getattr(context, "scene", None)
    settings = getattr(scene, "action_timeline_sync", None) if scene is not None else None
    if settings is None:
        return

    row = self.layout.row(align=True)
    row.prop(settings, "enabled", text="", icon='ACTION', toggle=True)
    row.operator("sync.action_timeline", text="", icon='FILE_REFRESH')
    row.popover(panel="SYNC_PT_action_timeline_settings", text="")


def register():
    bpy.utils.register_class(SYNC_PT_action_timeline_settings)
    for header_name in _HEADER_NAMES:
        header_cls = getattr(bpy.types, header_name, None)
        if header_cls is None:
            continue
        try:
            header_cls.remove(draw_timeline_sync_controls)
        except ValueError:
            pass
        header_cls.append(draw_timeline_sync_controls)


def unregister():
    for header_name in _HEADER_NAMES:
        header_cls = getattr(bpy.types, header_name, None)
        if header_cls is None:
            continue
        try:
            header_cls.remove(draw_timeline_sync_controls)
        except ValueError:
            pass
    bpy.utils.unregister_class(SYNC_PT_action_timeline_settings)
