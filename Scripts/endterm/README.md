# Editor scripts

They run inside the open UE 5.9 editor (`python -I ue.py script.py`). The project itself does not need them.

- `write_all.sh`: writes the graph sources from `dsl/` into the Blueprints, compiles, saves and then runs `tidy.sh`
- `tidy.sh` / `tidy_graphs.py`: removes stray and duplicate nodes and lays out every graph without overlaps (`tidy.sh check` only measures)
- `create_*.py`: steps in which the assets were created, in the order of development. Later steps replace parts of earlier ones: `create_inventory.py` and `create_inventory_ui.py` replaced the first pickups, the key item and the two separate end screens
- `build_level.py`, `build_menu.py`: build the maps
- `blender_props.py`, `icon_render.py`: props and inventory icons (Blender)
- `fix_weapon_meshes.py`: correct size and collision of the axe and rifle models
