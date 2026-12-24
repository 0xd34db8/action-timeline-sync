import bpy

_last_state = None
_is_syncing = False


def reset_state():
    global _last_state
    _last_state = None


def _resolve_view_layer(scene, depsgraph=None, view_layer=None):
    if view_layer is not None:
        return view_layer

    if depsgraph is not None:
        dg_view_layer = getattr(depsgraph, "view_layer", None)
        if dg_view_layer is not None:
            return dg_view_layer

    ctx_view_layer = getattr(bpy.context, "view_layer", None)
    if ctx_view_layer is not None:
        return ctx_view_layer

    if scene is not None:
        view_layers = getattr(scene, "view_layers", None)
        if view_layers:
            try:
                return view_layers[0]
            except (IndexError, TypeError):
                return None

    return None


def get_active_action_range(scene, depsgraph=None, view_layer=None):
    vl = _resolve_view_layer(scene, depsgraph=depsgraph, view_layer=view_layer)
    if vl is None:
        return None

    objects = getattr(vl, "objects", None)
    obj = getattr(objects, "active", None) if objects is not None else None
    if obj is None:
        return None

    anim_data = getattr(obj, "animation_data", None)
    action = getattr(anim_data, "action", None) if anim_data is not None else None
    if action is None:
        return None

    slot_handle = getattr(anim_data, "action_slot_handle", None)

    if getattr(action, "use_frame_range", False):
        start = int(action.frame_start)
        end = int(action.frame_end)
    else:
        frame_range = getattr(action, "frame_range", None)
        if frame_range is None:
            return None
        start = int(frame_range[0])
        end = int(frame_range[1])

    end = max(start, end)
    return (action, slot_handle, start, end)


def sync_scene_timeline(scene, depsgraph=None, view_layer=None, *, force=False, respect_enabled=True):
    global _last_state, _is_syncing

    if _is_syncing or scene is None:
        return None

    settings = getattr(scene, "action_timeline_sync", None)
    if respect_enabled and (settings is None or not settings.enabled):
        return None

    result = get_active_action_range(scene, depsgraph=depsgraph, view_layer=view_layer)
    if result is None:
        return None

    action, slot_handle, start, end = result
    state = (scene.as_pointer(), action.name, slot_handle, start, end)

    if not force and state == _last_state:
        return None

    _is_syncing = True
    try:
        # Update cached state before mutating scene properties to avoid feedback loops.
        _last_state = state

        if scene.frame_start != start:
            scene.frame_start = start
        if scene.frame_end != end:
            scene.frame_end = end
        if settings is not None and settings.jump_playhead and scene.frame_current != start:
            scene.frame_current = start
    finally:
        _is_syncing = False

    return (action.name, start, end)


@bpy.app.handlers.persistent
def _on_depsgraph_update(scene, depsgraph):
    sync_scene_timeline(scene, depsgraph=depsgraph, force=False, respect_enabled=True)


@bpy.app.handlers.persistent
def _on_load_post(_filepath):
    reset_state()
    scene = getattr(bpy.context, "scene", None)
    if scene is not None:
        sync_scene_timeline(scene, force=True, respect_enabled=True)


@bpy.app.handlers.persistent
def _on_undo_redo_post(_scene):
    reset_state()


def _handler_specs():
    return (
        (bpy.app.handlers.depsgraph_update_post, _on_depsgraph_update),
        (bpy.app.handlers.load_post, _on_load_post),
        (bpy.app.handlers.undo_post, _on_undo_redo_post),
        (bpy.app.handlers.redo_post, _on_undo_redo_post),
    )


def _remove_matching_handlers(handler_list, func):
    handler_list[:] = [
        h
        for h in handler_list
        if h is not func
        and not (
            getattr(h, "__module__", "") == __name__
            and getattr(h, "__name__", "") == func.__name__
        )
    ]


def register():
    for handler_list, func in _handler_specs():
        _remove_matching_handlers(handler_list, func)
        handler_list.append(func)
    reset_state()


def unregister():
    for handler_list, func in _handler_specs():
        _remove_matching_handlers(handler_list, func)
    reset_state()
