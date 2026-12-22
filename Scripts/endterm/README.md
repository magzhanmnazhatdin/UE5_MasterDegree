# Editor scripts

They run inside the open UE 5.9 editor (`python -I ue.py script.py`). The project itself does not need them.

- `write_all.sh`: writes the graph sources from `dsl/` into the Blueprints, compiles, saves and then runs `tidy.sh`
- `tidy.sh` / `tidy_graphs.py`: removes stray and duplicate nodes and lays out every graph without overlaps (`tidy.sh check` only measures)
- `create_*.py`: steps in which the assets were created, in the order of development. Later steps replace parts of earlier ones: `create_inventory.py` and `create_inventory_ui.py` replaced the first pickups, the key item and the two separate end screens
- `build_level.py`, `build_menu.py`: build the maps
- `blender_props.py` (parts of every prop), `prop_kit.py` (shapes, worn materials, baking, export): props in Blender
- `import_props.py`, `props_to_bps.py`: import textures, materials and meshes, then fit them into the Blueprints
- `prop_icons.py` (Blender), `icon_dump.py` + `icon_render.py` (weapons): inventory icons
- `blender_rerig.py` (Blender): moves a Mixamo character onto the Manny bones and unpacks its textures
- `setup_enemy_models.py`: imports the two enemy models, builds their materials and puts them into the enemy Blueprints. The original Mixamo files are not in the repository, only the transferred `SourceAssets/Rerig/SKM_*_Manny.fbx`
- `fix_weapon_meshes.py`: correct size and collision of the axe and rifle models
