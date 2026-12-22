"""Builds /Game/Maps/L_Endterm: the BLACKOUT - Sector 7 facility, from basic shapes + gameplay actors.

Layout (X = forward). Floor z=0, walls 500 high.
  R1 Security (spawn)      x 0..1600       -> C1
  R2 Generator Hall A      x 3200..5600    + storage room (fuse, brute) on +Y
  R3 Power Lab             x 7200..9600    electrified floor, lever, generator B
  R4 Server Room           x 11200..13600  sequence puzzle -> generator C room on +Y
  R5 Extraction            x 15200..17200  door opens when all 3 generators are online
"""
import unreal, json, math
from pathlib import Path

L = unreal.load_asset
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
lib = unreal.EditorAssetLibrary
MAP = "/Game/Maps/L_Endterm"
H = 500.0
T = 40.0

unreal.EditorLoadingAndSavingUtils.new_blank_map(False)  # built from scratch, saved over MAP at the end

CUBE = L("/Engine/BasicShapes/Cube")
CYL = L("/Engine/BasicShapes/Cylinder")
MAT = lambda n: L(f"/Game/Gameplay/Materials/{n}")
G = lambda n: L(f"/Game/Gameplay/{n}").generated_class()
count = {"n": 0}


def label(a, name, folder):
    count["n"] += 1
    a.set_actor_label(f"{name}_{count['n']:03d}")
    a.set_folder_path(folder)
    return a


def box(x0, x1, y0, y1, z0, z1, mat="MI_Concrete", folder="Geometry", name="Block"):
    a = eas.spawn_actor_from_object(CUBE, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))
    a.static_mesh_component.set_material(0, MAT(mat))
    return label(a, name, folder)


def wall_x(x, y0, y1, gaps=(), mat="MI_Concrete", z0=0.0, z1=H):
    """Wall along Y at constant X with door gaps [(centerY, width, height)]."""
    segs = [(y0, y1)]
    for c, w, h in gaps:
        new = []
        for a, b in segs:
            if c - w / 2 > a:
                new.append((a, min(b, c - w / 2)))
            if c + w / 2 < b:
                new.append((max(a, c + w / 2), b))
        segs = new
        box(x - T / 2, x + T / 2, c - w / 2, c + w / 2, h, z1, mat, name="Lintel")
    for a, b in segs:
        if b - a > 1:
            box(x - T / 2, x + T / 2, a, b, z0, z1, mat, name="Wall")


def wall_y(y, x0, x1, gaps=(), mat="MI_Concrete", z0=0.0, z1=H):
    segs = [(x0, x1)]
    for c, w, h in gaps:
        new = []
        for a, b in segs:
            if c - w / 2 > a:
                new.append((a, min(b, c - w / 2)))
            if c + w / 2 < b:
                new.append((max(a, c + w / 2), b))
        segs = new
        box(c - w / 2, c + w / 2, y - T / 2, y + T / 2, h, z1, mat, name="Lintel")
    for a, b in segs:
        if b - a > 1:
            box(a, b, y - T / 2, y + T / 2, z0, z1, mat, name="Wall")


def room(x0, x1, y0, y1, gaps_w=(), gaps_e=(), gaps_s=(), gaps_n=(), floor="MI_Floor", wall="MI_Wall", south=True):
    box(x0, x1, y0, y1, -40, 0, floor, name="Floor")
    box(x0, x1, y0, y1, H, H + 40, "MI_Ceiling", name="Ceiling")
    wall_x(x0, y0, y1, gaps_w, wall)
    wall_x(x1, y0, y1, gaps_e, wall)
    if south:  # side rooms share this wall (and its doorway) with the main hall
        wall_y(y0, x0, x1, gaps_s, wall)
    wall_y(y1, x0, x1, gaps_n, wall)
    # trim strip along the walls for some readable shape in the dark
    for yy, gaps in ((y0 + T / 2 + 5, gaps_s), (y1 - T / 2 - 5, gaps_n)):
        if yy < y1 - 100 and not south:
            continue
        cuts = [x0 + 30] + [v for c, w, _ in gaps for v in (c - w / 2, c + w / 2)] + [x1 - 30]
        for a, b in zip(cuts[::2], cuts[1::2]):  # no trim across doorways
            box(a, b, yy - 5, yy + 5, 0, 30, "MI_MetalDark", "Geometry/Trim", "Trim")


def corridor(x0, x1, w=500, floor="MI_Floor"):
    box(x0, x1, -w / 2, w / 2, -40, 0, floor, name="Floor")
    box(x0, x1, -w / 2, w / 2, 400, 440, "MI_Ceiling", name="Ceiling")
    for y in (-w / 2 + 45, w / 2 - 45):  # painted walkway lines
        box(x0, x1, y - 4, y + 4, 0, 0.6, "MI_HazardYellow", "Geometry/Trim", "Line")
    wall_y(-w / 2, x0, x1, (), "MI_CorridorWall", z1=400)
    wall_y(w / 2, x0, x1, (), "MI_CorridorWall", z1=400)
    # pipes along the corridor ceiling
    for y in (-w / 2 + 50, w / 2 - 50):
        p = eas.spawn_actor_from_object(CYL, unreal.Vector((x0 + x1) / 2, y, 360))
        p.set_actor_rotation(unreal.Rotator(roll=0, pitch=90, yaw=0), False)
        p.set_actor_scale3d(unreal.Vector(0.25, 0.25, (x1 - x0) / 100))
        p.static_mesh_component.set_material(0, MAT("MI_MetalDark"))
        label(p, "Pipe", "Geometry/Pipes")


def spawn(cls, loc, yaw=0.0, name=None, folder="Gameplay", tags=None, **props):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    for k, v in props.items():
        a.set_editor_property(k, v)
    if tags:
        a.set_editor_property("tags", tags)
    return label(a, name or cls.get_name().replace("_C", ""), folder)


def light(x, y, zone, powered=False, z=H - 10):
    return spawn(G("BP_PowerLight"), (x, y, z), name="Light", folder="Lighting/" + zone, tags=[zone], bPowered=powered)


def prop(name, x, y, yaw=0.0, s=1.0, z=0.0, folder="Props"):
    a = eas.spawn_actor_from_object(L(f"/Game/Props/{name}"), unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(s, s, s))
    return label(a, name.replace("SM_", ""), folder)


def crate(x, y, sx=1.2, sy=1.2, sz=1.2, mat=None):
    """Cover: Blender supply crates (stacked when tall)."""
    sc = min(sx, sy)
    prop("SM_Crate", x, y, (x * 7 + y * 3) % 30 - 15, sc, 0, "Props/Cover")
    if sz > sc + 0.2:
        prop("SM_Crate", x, y, (x * 3) % 40 - 20, sc * 0.7, sc * 104, "Props/Cover")


def door(x, y, yaw, tag, folder="Gameplay/Doors", start_open=False):
    return spawn(G("BP_Door"), (x, y, 0), yaw, "Door", folder, [tag], bStartOpen=start_open)


def hint(x, y, text, ex=200, ey=250):
    a = spawn(G("BP_MessageTrigger"), (x, y, 120), name="Hint", folder="Gameplay/Hints", Message=unreal.Text(text))
    a.get_editor_property("Trigger").set_editor_property("box_extent", unreal.Vector(ex, ey, 150))
    return a


def wall_text(x, y, z, yaw, text, size=60.0, color=(40, 200, 255)):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    c = a.text_render
    c.set_editor_property("text", unreal.Text(text))
    c.set_editor_property("world_size", size)
    c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    c.set_editor_property("text_material", L("/Engine/EngineMaterials/UnlitText"))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    return label(a, "Sign", "Signs")


def enemy(kind, x, y, yaw=180.0, folder="Enemies"):
    return spawn(L(f"/Game/Characters/Enemies/BP_Enemy_{kind}").generated_class(), (x, y, 100), yaw, kind, folder)


def table(x0, x1, y0, y1, h=90):
    box(x0, x1, y0, y1, h - 8, h, "MI_Metal", "Props", "TableTop")
    for x in (x0 + 8, x1 - 8):
        for y in (y0 + 8, y1 - 8):
            box(x - 5, x + 5, y - 5, y + 5, 0, h - 8, "MI_MetalDark", "Props", "TableLeg")


def pillar(x, y):
    box(x - 45, x + 45, y - 45, y + 45, 0, H, "MI_WallDark", "Geometry/Pillars", "Pillar")
    box(x - 50, x + 50, y - 50, y + 50, 0, 45, "MI_HazardYellow", "Geometry/Pillars", "PillarBase")


def beam(x, y0, y1):
    box(x - 20, x + 20, y0, y1, H - 45, H, "MI_MetalDark", "Geometry/Beams", "Beam")


def pickup(kind, x, y, z=0, **props):
    return spawn(G(f"BP_Pickup_{kind}"), (x, y, z), name=f"Pickup_{kind}", folder="Gameplay/Pickups", **props)


# ================= geometry =================
DOOR_W, DOOR_H = 400, 340
# R1 security / spawn
room(0, 1600, -800, 800, gaps_e=[(0, DOOR_W, DOOR_H)])
corridor(1600, 3200)
# R2 generator hall A + storage
room(3200, 5600, -1400, 1400, gaps_w=[(0, DOOR_W, DOOR_H)], gaps_e=[(0, DOOR_W, DOOR_H)], gaps_n=[(4400, DOOR_W, DOOR_H)])
room(3600, 5200, 1400, 2600, south=False)
corridor(5600, 7200)
# R3 power lab
room(7200, 9600, -1400, 1400, gaps_w=[(0, DOOR_W, DOOR_H)], gaps_e=[(0, DOOR_W, DOOR_H)])
corridor(9600, 11200)
# R4 server room + generator C room
room(11200, 13600, -1400, 1400, gaps_w=[(0, DOOR_W, DOOR_H)], gaps_e=[(0, DOOR_W, DOOR_H)], gaps_n=[(12400, DOOR_W, DOOR_H)])
room(11600, 13200, 1400, 2600, south=False)
corridor(13600, 15200)
# R5 extraction
room(15200, 17200, -1000, 1000, gaps_w=[(0, DOOR_W, DOOR_H)], floor="MI_Floor", wall="MI_WallDark")

# ================= R1: security (tutorial) =================
spawn(unreal.PlayerStart, (300, 0, 100), 0, "PlayerStart", "Gameplay")
for x in (400, 1200):
    for y in (-400, 400):
        light(x, y, "Zone0", True)
table(700, 1000, -700, -550)
pickup("Weapon", 850, -600, 45, WeaponClass=L("/Game/Weapons/Blueprints/BP_Weapon_Pistol").generated_class(), PreviewMesh=L("/Game/Weapons/Pistol/Meshes/SKM_Pistol"), PickupMessage=unreal.Text("Pistol acquired  [2]"))
pickup("Ammo", 950, 600)
crate(1300, 600); crate(1300, 470, 1, 1, 0.8)
hint(500, 0, "Sector 7 is dark. Restore power to the three generators and reach the extraction lift.", 250, 700)
hint(1400, 0, "WASD move, Shift sprint, RMB aim, LMB attack, R reload, E interact, 1-3 weapons", 150, 700)
wall_text(1580, 0, 420, 180, "SECTOR 7", 90, (255, 120, 30))

for (x, y, yaw) in ((150, -700, 0), (250, -700, 30), (1450, -680, 10)):
    prop("SM_Barrel", x, y, yaw)
prop("SM_AmmoBox", 760, -640, 20, 1.0, 90)

# ================= C1 =================
light(2400, 0, "Zone0", True, 390)
pickup("Health", 2400, 180)

# ================= R2: generator hall A =================
for x in (3700, 4400, 5100):
    for y in (-900, 900):
        light(x, y, "Zone1")
pickup("Weapon", 3500, -1150, WeaponClass=L("/Game/Weapons/Blueprints/BP_Weapon_Rifle").generated_class(), PreviewMesh=L("/Game/Weapons/Rifle/Meshes/SKM_Rifle"), PickupMessage=unreal.Text("Rifle acquired  [3]"))
hint(3450, 0, "Generator A is offline. Find a replacement fuse.", 200, 400)
for (x, y) in ((3900, -300), (4300, 500), (4800, -500), (5100, 300), (4000, 900)):
    crate(x, y, 1.5, 1.0, 1.1)
crate(4400, -1000, 1.4, 1.4, 1.8)
for x in (4050, 4750):
    beam(x, -1400, 1400)
    for y in (-750, 750):
        pillar(x, y)
gen_a = spawn(G("BP_Generator"), (5250, -1150, 0), 180, "Generator_A", "Gameplay/Objectives", ObjectiveId="GeneratorA", RequiredItem="Fuse", TargetTag="Zone1")
spawn(G("BP_KeyItem"), (4400, 2490, 70), 0, "Fuse", "Gameplay/Objectives")
table(4250, 4550, 2440, 2560)
light(4400, 2000, "Zone1")
crate(3800, 1700, 1.2, 1.2, 1.5); crate(5000, 1700, 1.2, 1.2, 1.5)
pickup("Health", 5000, 2400)
enemy("Rifleman", 5000, 600, 180)
enemy("Rifleman", 4600, -900, 180)
enemy("Brute", 4400, 2000, -90)

for (x, y) in ((3350, 1250), (3450, 1270), (5450, 1200), (3800, 2450), (5050, 1500)):
    prop("SM_Barrel", x, y, x % 90)

# ================= C2 =================
light(6400, 0, "Zone1", False, 390)
pickup("Ammo", 6400, -180)

# ================= R3: power lab (electrified floor) =================
for x in (7700, 8400, 9100):
    for y in (-900, 900):
        light(x, y, "Zone2")
hz = spawn(G("BP_HazardField"), (8400, 0, 0), 0, "ElectrifiedFloor", "Gameplay/Hazards", ["LabGrid"])
hz.set_actor_scale3d(unreal.Vector(3.0, 7.0, 1.0))
hint(7400, 0, "The floor grid is live. Find a way to cut its power.", 150, 400)
spawn(G("BP_Switch"), (7500, 1352, 0), 0, "GridLever", "Gameplay/Objectives", TargetTag="LabGrid")
box(7440, 7560, 1240, 1370, 0, 0.8, "MI_HazardYellow", "Props", "LeverMark")
wall_text(7500, 1376, 210, -90, "FLOOR GRID POWER", 26, (255, 170, 60))
spawn(G("BP_Generator"), (9500, -420, 0), -90, "Generator_B", "Gameplay/Objectives", ObjectiveId="GeneratorB", TargetTag="Zone2")
for (x, y) in ((9200, -700), (9200, 700), (7600, -700)):
    crate(x, y, 1.0, 1.6, 1.2)
enemy("Rifleman", 9300, -1000, 180)
enemy("Rifleman", 9300, 1000, 180)
pickup("Health", 7400, -1200)
wall_text(7220, -1000, 300, 0, "OVERRIDE CODE:\nCHARLIE - ALPHA - BRAVO", 45, (255, 200, 40))

for x in (7790, 9010):  # painted edge around the live grid
    box(x - 10, x + 10, -1380, 1380, 0, 1.5, "MI_HazardYellow", "Geometry/Trim", "HazardLine")
for x in (7600, 9200):
    beam(x, -1400, 1400)
for (x, y) in ((9450, 1250), (9450, -1250), (7350, -1250)):
    prop("SM_Barrel", x, y, y % 70)
prop("SM_Console", 7270, -1000, 90)

# ================= C3 =================
light(10400, 0, "Zone2", False, 390)
pickup("Ammo", 10400, 180)

# ================= R4: server room + sequence puzzle =================
for x in (11700, 12400, 13100):
    for y in (-900, 900):
        light(x, y, "Zone3")
RACK = 102  # rack width: closed rows with walkable aisles between them, fronts face the middle of the hall
for y, yaw in ((-1050, -90), (-600, -90), (450, 90), (850, 90)):
    for x0 in (11650, 12700):
        for i in range(6):
            prop("SM_ServerRack", x0 + i * RACK, y, yaw, 1.0, 0, "Props/Servers")
for x in (12050, 12750):
    beam(x, -1400, 1400)
cons = []
for i, (name, x) in enumerate((("ALPHA", 11650), ("BRAVO", 12000), ("CHARLIE", 12800))):
    c = spawn(G("BP_SequenceConsole"), (x, 1300, 0), 0, "Console_" + name, "Gameplay/Puzzle", ConsoleIndex=i, Symbol=unreal.Text(name))
    cons.append(c)
pz = spawn(G("BP_SequencePuzzle"), (12400, 1370, 400), -90, "SequencePuzzle", "Gameplay/Puzzle", TargetTag="ServerDoor", ObjectiveId="Puzzle")
pz.set_editor_property("Consoles", cons)
pz.set_editor_property("CorrectOrder", [2, 0, 1])
pz.get_editor_property("Hint").set_editor_property("text", unreal.Text("ENTER OVERRIDE SEQUENCE"))
door(12400, 1400, 0, "ServerDoor")
spawn(G("BP_Generator"), (12400, 2450, 0), 0, "Generator_C", "Gameplay/Objectives", ObjectiveId="GeneratorC", TargetTag="Zone3")
light(12400, 2000, "Zone3")
hint(11400, 0, "The generator room is sealed. The override code was posted in the power lab.", 150, 400)
enemy("Brute", 12400, 0, 180)
enemy("Rifleman", 13200, -200, 180)
pickup("Ammo", 11500, -1200)

# ================= C4 + R5: extraction =================
light(14400, 0, "Exit", False, 390)
door(15200, 0, 90, "Exit")
for x in (15700, 16700):
    for y in (-600, 600):
        light(x, y, "Exit")
spawn(G("BP_ExitLift"), (16600, 0, 0), 0, "ExtractionLift", "Gameplay/Objectives", ["Exit"])
wall_text(17180, 0, 420, 180, "EXTRACTION", 80, (60, 255, 120))
enemy("Rifleman", 14300, 150, 180)
enemy("Rifleman", 16900, -650, 180)
enemy("Brute", 16900, 650, 180)
crate(16050, -420, 1.3, 1.3, 1.2); crate(16050, 420, 1.3, 1.3, 1.2)
for y in (-900, 900):
    prop("SM_Barrel", 17050, y, 20)
pickup("Health", 13900, -180)
pickup("Health", 15450, -800)

# ================= zone names: above the way in, so the player always knows where they are =================
for x, name in ((3200, "GENERATOR HALL A"), (7200, "POWER LAB  -  GENERATOR B"), (11200, "SERVER ROOM"), (15200, "EXTRACTION")):
    wall_text(x - 22, 0, 350, 180, name, 34, (255, 170, 60))
wall_text(4400, 1378, 380, -90, "FUSE STORAGE", 45, (255, 170, 60))
tone = L("/Game/Audio/Sounds/Ambience/Lyra_RoomTone_01")
tone.set_editor_property("looping", True); lib.save_loaded_asset(tone, False)
amb = eas.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(300, 0, 200))
amb.audio_component.set_editor_property("sound", tone)
amb.audio_component.set_editor_property("volume_multiplier", 0.6)
amb.audio_component.set_editor_property("allow_spatialization", False)
label(amb, "RoomTone", "Audio")

# ================= lighting, nav, post =================
sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 2000))
sky.light_component.set_editor_property("intensity", 1.8)
sky.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sky.light_component.set_editor_property("cubemap", L("/Engine/MapTemplates/Sky/SunsetAmbientCubemap"))
label(sky, "SkyLight", "Lighting")
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
fc = fog.component
fc.set_editor_property("fog_density", 0.02)
fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.02, 0.025, 0.035, 1))
fc.set_editor_property("enable_volumetric_fog", True)
label(fog, "Fog", "Lighting")
pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_editor_property("unbound", True)
s = pp.settings
for k, v in [("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 1.0),
             ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 1.0),
             ("override_vignette_intensity", True), ("vignette_intensity", 0.55),
             ("override_bloom_intensity", True), ("bloom_intensity", 0.9),
             ("override_film_grain_intensity", True), ("film_grain_intensity", 0.15),
             ("override_color_saturation", True), ("color_saturation", unreal.Vector4(0.9, 0.95, 1.0, 1.0))]:
    try:
        s.set_editor_property(k, v)
    except Exception:
        pass
pp.set_editor_property("settings", s)
label(pp, "PostProcess", "Lighting")
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(8600, 600, 200))
nb = unreal.new_object(unreal.load_class(None, "/Script/UnrealEd.CubeBuilder"))  # python-spawned volumes have no brush
nb.set_editor_property("x", 18800.0); nb.set_editor_property("y", 5400.0); nb.set_editor_property("z", 1000.0)
eas.rebuild_brush(nav, nb)
label(nav, "NavBounds", "Nav")
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
ws.set_editor_property("default_game_mode", L("/Game/Core/Framework/BP_EndtermGameMode").generated_class())
unreal.SystemLibrary.execute_console_command(None, "RebuildNavigation")
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.RecastNavMesh):
        a.set_editor_property("runtime_generation", unreal.RuntimeGenerationType.DYNAMIC)
unreal.SystemLibrary.execute_console_command(None, "RebuildNavigation")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not unreal.EditorLoadingAndSavingUtils.save_map(world, MAP):
    raise RuntimeError('save failed')
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps({"actors": count["n"]}))
