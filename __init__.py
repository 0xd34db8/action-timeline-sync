from . import operators, properties, sync, ui


def register():
    properties.register()
    operators.register()
    ui.register()
    sync.register()


def unregister():
    sync.unregister()
    ui.unregister()
    operators.unregister()
    properties.unregister()
