"""Core gameplay classes, part 3: game mode and player controller (structure + defaults)."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *

out = {}
F = "/Game/Core/Framework"
pc = ensure_bp(F, "BP_EndtermPlayerController", unreal.PlayerController)
for n, t in [("HUDWidget", "UserWidget Object Reference"), ("EndScreenWidget", "UserWidget Object Reference"),
             ("PauseWidget", "UserWidget Object Reference"),
             ("HUDClass", "UserWidget Class Reference"), ("VictoryClass", "UserWidget Class Reference"),
             ("GameOverClass", "UserWidget Class Reference"), ("PauseClass", "UserWidget Class Reference"),
             ("MainMenuLevel", "Name")]:
    var(pc, n, t, "UI")
fn(pc, "HandleGameEnded", [("bVictory", "Boolean")])
fn(pc, "RestartLevel", [])
fn(pc, "GoToMainMenu", [])
fn(pc, "TogglePause", [])
fn(pc, "SetUIMode", [("bUI", "Boolean"), ("Focus", "UserWidget Object Reference")])
out["pc"] = compile_save(pc)

gm = ensure_bp(F, "BP_EndtermGameMode", unreal.GameModeBase)
for n, t in [("RequiredObjectives", "Integer"), ("EnemiesKilled", "Integer"), ("bGameOver", "Boolean"),
             ("bExitOpen", "Boolean"), ("StartTime", "Float"), ("EndDelay", "Float"), ("ExitTag", "Name")]:
    var(gm, n, t, "Game")
var(gm, "CompletedObjectives", "Name", "Game", container="Array")
fn(gm, "EndGame", [("bVictory", "Boolean")])
fn(gm, "LoseGame", [])
fn(gm, "OpenExit", [])
fn(gm, "GetElapsedTime", [], [("Seconds", "Float")], pure=True)
out["gm"] = compile_save(gm)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
