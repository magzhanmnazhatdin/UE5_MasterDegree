"""Helpers used by the asset-creation scripts that run inside the editor."""
import unreal

BT = unreal.BlueprintToolset
lib = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary


def ensure_bp(folder, name, parent):
    path = f"{folder}/{name}"
    if lib.does_asset_exist(path):
        return unreal.load_asset(path)
    parent_cls = parent if isinstance(parent, unreal.Class) else parent.static_class() if hasattr(parent, "static_class") else parent
    return BT.create(folder, name, parent_cls)


def bp_class(path):
    """Generated class of a Blueprint asset path."""
    return unreal.load_asset(path).generated_class()


def fn(bp, name, inputs=(), outputs=(), pure=False, const=False):
    flags = unreal.BlueprintFunctionFlags()
    if pure:
        flags.set_editor_property("is_pure", True)
    if const:
        flags.set_editor_property("is_const", True)
    g = BT.add_function_graph(bp, name, flags)
    for pname, ptype in inputs:
        _param(g, pname, ptype, True)
    for pname, ptype in outputs:
        _param(g, pname, ptype, False)
    return g


def _param(g, pname, ptype, is_input):
    try:
        BT.add_function_param(g, pname, ptype, is_input, unreal.BlueprintFunctionParamOptions())
    except Exception as e:
        if "already" not in str(e).lower() and "exist" not in str(e).lower():
            raise


def var(bp, name, vtype, category=None, tooltip=None, container=None):
    opts = unreal.BlueprintAddVariableOptions()
    if container:
        opts.set_editor_property("container_type", getattr(unreal.BlueprintContainerType, container.upper()))
    if category:
        opts.set_editor_property("category", category)
    if tooltip:
        opts.set_editor_property("tooltip", tooltip)
    try:
        if isinstance(vtype, str):
            BT.add_variable(bp, name, vtype, opts)
        else:
            BT.add_object_variable(bp, name, vtype, opts)
    except Exception as e:
        if "already" not in str(e).lower() and "exist" not in str(e).lower() and "taken" not in str(e).lower():
            raise


def handles(bp):
    return sds.k2_gather_subobject_data_for_blueprint(bp)


def find_component(bp, name):
    for h in handles(bp):
        d = SDL.get_data(h)
        if str(SDL.get_variable_name(d)) == name:
            return h, SDL.get_object(d)
    return None, None


def add_component(bp, cls, name, parent_name=None):
    h, obj = find_component(bp, name)
    if h is not None:
        return obj
    hs = handles(bp)
    parent = hs[0]
    if parent_name:
        ph, _ = find_component(bp, parent_name)
        if ph is not None:
            parent = ph
    params = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
    nh, fail = sds.add_new_subobject(params)
    if not SDL.is_handle_valid(nh):
        raise RuntimeError(f"add {name} failed: {fail}")
    sds.rename_subobject(nh, unreal.Text(name))
    return SDL.get_object(SDL.get_data(nh))


def compile_save(bp):
    BT.compile_blueprint(bp)
    lib.save_loaded_asset(bp, False)
    return str(bp.get_editor_property("status"))


def cdo(bp):
    return unreal.get_default_object(bp.generated_class())
