# BLACKOUT — Sector 7

A small third-person action game made in **Unreal Engine 5.9, Blueprints only** (no C++), as the final project for *Unreal for SE*.

## Quick start (play the build)

Requirements: Windows 10/11 x64 with a DirectX 12 capable GPU, about 1.5 GB of free disk space, and [Git](https://git-scm.com/) with [Git LFS](https://git-lfs.com/) (the build is about 580 MB and lives in LFS).

```powershell
git lfs install
git clone https://github.com/magzhanmnazhatdin/UE5_MasterDegree.git
cd UE5_MasterDegree
Packaged\Windows\Task0.exe
```

If you cloned without LFS, run `git lfs pull` inside the repository. GitHub's *Download ZIP* only contains small LFS pointer files, not the game, so use `git clone`. The game starts in the main menu; press **Play**.

To work on the project instead, open `Task0.uproject` in Unreal Engine 5.9 (see [Build](#build)).

## Idea and setting

Research facility *Sector 7* lost power, and armed intruders have taken it over. You play a SWAT operative who goes in alone, armed only with an axe. To get out, you have to restore power to the extraction lift: bring **three generators** back online, each behind its own puzzle, and fight through riflemen and heavy brutes along the way. The lift opens once all three generators are online. Reaching it wins the game. Dying ends the run.

The mood is a dark bunker: red emergency lighting in the unpowered zones, a flashlight on the hero, and white light that returns to each zone as you restore its power.

## How to play

| Key | Action |
|---|---|
| W A S D / mouse | Move / look |
| Shift | Sprint |
| Space | Jump |
| Left mouse | Attack / fire |
| Right mouse | Aim |
| R | Reload |
| E | Interact / pick up an item |
| Mouse wheel or 1 – 6 | Select an inventory slot (selecting a weapon takes it in hand) |
| F | Use the selected item (medkit, ammo box) |
| G | Drop the selected item |
| Esc or P | Pause |

**Inventory.** Everything you find goes into six slots at the bottom of the screen. Medkits and ammo boxes are kept until you use them, and are not wasted when you don't need them. When all slots are full, an item stays where it is until you drop something. A dropped weapon remembers its ammo.

**Walkthrough (spoilers):**
1. **Security room.** Pick up the pistol and ammo, then read the hints on the walls.
2. **Hall A.** Generator A needs a **fuse**. It is in the *Fuse storage* room on the side, guarded by a brute; two riflemen patrol the hall. The rifle lies by the left wall of the hall.
3. **Lab.** The floor in front of Generator B is **electrified**. Pull the *Floor grid power* lever in the corner to cut the power to the floor, then start the generator. The wall shows the override code *CHARLIE – ALPHA – BRAVO*.
4. **Server room.** Enter the code on the three consoles in that order. A wrong console resets the sequence. The correct code opens the door to Generator C.
5. **Extraction.** With all three generators online, the exit door opens. Beat the last rifleman and brute, then step onto the lift to win.

The victory screen shows your time and how many enemies you defeated. Both end screens have **Restart** and **Main Menu** buttons.

## What is implemented

| Requirement | Where |
|---|---|
| Main menu (Play, Quit) | `L_MainMenu`, `WBP_MainMenu`, `BP_MenuGameMode` |
| Inventory | `BPC_Inventory` (6 slots: pick up, select, use, drop), items as data assets `DA_Item_*` of `BP_ItemBase` classes, `BP_ItemPickup` in the world, `WBP_InventorySlot` in the HUD |
| HUD | `WBP_HUD`: health bar, inventory slots, weapon and ammo, objective counter, interaction prompt, messages, hit marker, red flash when hurt |
| Victory / Game Over (Restart, Main Menu) | `WBP_EndScreen` (one screen for both results); pause menu `WBP_Pause` |
| Objective and win/lose conditions | `BP_EndtermGameMode` through the `BPI_GameFlow` interface |
| Weapons | Axe (melee), pistol (semi-auto), rifle (automatic), in `Content/Weapons/Blueprints`, all children of `BP_WeaponBase` |
| Enemy types | `BP_Enemy_Rifleman` (ranged bursts) and `BP_Enemy_Brute` (tough, melee), children of `BP_EnemyBase` |
| Enemy AI | `BP_EnemyController` (AI Perception, sight) + Behavior Tree `BT_Enemy` (patrol → chase → attack) with tasks `BTT_FindPatrolPoint`, `BTT_ApproachTarget`, `BTT_Attack` |
| Puzzles | Fuse from the inventory + generator, lever + electrified floor, ordered code consoles (`BP_SequencePuzzle`) |
| Level | `L_Endterm`: 5 zones connected by corridors, with a nav mesh, lighting that changes when power returns, and pickups |
| Feedback | Muzzle flash, tracer, sparks and bullet holes (`BP_ShotEffect`, `BP_ImpactEffect`); hit and kill markers; sounds for weapons, impacts, pickups, doors, generators and both endings; hit reactions; ragdoll deaths; on-screen messages |

## Architecture (Blueprints, SOLID-style)

- **Components hold the reusable behaviour.** The hero and the enemies share `BPC_Health` and `BPC_WeaponHandler`. The hero also has `BPC_Interaction` and `BPC_Inventory`. A character only wires them together.
- **Interfaces instead of casts.** Actors talk through interfaces: `BPI_Interactable` (anything you can use), `BPI_Activatable` (doors, lights, hazards and the lift switched by tags), `BPI_PickupReceiver` (anything that can take health or ammo), `BPI_GameFlow` (gameplay → game mode) and `BPI_AnimState` (character → anim blueprint).
- **Template method for interactables.** `BP_InteractableBase` handles prompts, single use, sounds and activating targets by tag. Each child (generator, item pickup, switch, console) overrides only `OnInteracted`. Items follow the same pattern: `BP_ItemBase` declares `UseItem`, `OnAdded`, `OnSelected` and `OnRemoved`, and the health, ammo and weapon items override what they need.
- **Data over code.** A new item is a new data asset (name, icon, model, amount), not a new Blueprint. Enemy types, weapons and props differ only in their default values (health, range, weapon class, display mesh). There is no per-type logic.
- **Events, not polling.** The HUD listens to the components' event dispatchers. Interaction checks run 10 times a second on a timer, not on Tick.
- **One animation blueprint** (`ABP_Humanoid`) drives the hero and all enemies on the Manny skeleton, using Lyra animations. Weapons sit in the `HandGrip_R` socket and two-bone IK keeps the left hand on the gun (released while reloading).

## Assets

- Hero: a SWAT character re-rigged onto the UE5 Manny skeleton, so all Manny/Lyra animations work without retargeting.
- Enemies: Mixamo characters *Vanguard* (brute) and *Ch18* (rifleman), moved onto the same Manny skeleton with `Scripts/endterm/blender_rerig.py`. They share the master material `M_Enemy`.
- Animations and sounds: from the Lyra Starter Game sample (Epic Games).
- Props (generator, fuse, lever, console, crate, barrel, server rack, medkit, ammo box, ceiling lamp): modelled in Blender after ChatGPT-generated reference photos, one photo per prop (`SourceAssets/Props/Reference`). `Scripts/endterm/blender_props.py` builds the parts and bakes the worn paint, rust and dirt into colour, roughness/metal and normal textures; all props share the master material `M_Prop`.
- Weapons: existing project assets.
- Inventory icons: rendered from the same models (`SourceAssets/Icons/`).

## Repository layout

- `Content/Core`: components, interfaces, inventory items, game mode and player controller
- `Content/Characters`: hero, enemies (+ AI), shared animation blueprint
- `Content/Gameplay`: interactables, puzzles, pickups, materials
- `Content/Weapons`, `Content/UI/Endterm`, `Content/Props`, `Content/Audio`
- `Content/Maps/L_MainMenu`, `Content/Maps/L_Endterm`
- `Scripts/endterm`: editor Python scripts that built the level, the menu, the materials and the props
- `Docs/FINAL_DEFENSE_GUIDE.md`: detailed explanation (in Russian) for the project defense

## Build

The ready Windows build is in `Packaged/Windows` (see [Quick start](#quick-start-play-the-build)).

Open `Task0.uproject` in UE 5.9 and press Play (the editor starts on `L_Endterm`), or package with *Platforms → Windows → Package Project*. Only `L_MainMenu` and `L_Endterm` are cooked. The packaged game starts in the main menu.

## Status and notes

- In the editor, a test bot has played the level through to the extraction lift: three generators online, all 10 enemies defeated, game finished (checked on an earlier commit, not the latest). The victory screen itself was not separately confirmed. In the packaged build, the menu, game start and the first fight were checked, but it has not been played through to the end, so puzzle balance and the victory path may still need tuning.
- The game is Blueprints only. The Python and Blender scripts in `Scripts/endterm` are editor and asset-pipeline tools, not game code.
- Lyra Starter Game animations and sounds belong to Epic Games and are used under the Unreal Engine EULA. Mixamo characters are used under Adobe's Mixamo terms.
- More detail for the project defense is in `Docs/FINAL_DEFENSE_GUIDE.md` (Russian).
