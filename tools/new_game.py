#!/usr/bin/env python3
"""Create the standard structure for one game: new_game.py <slug> <output folder> <template game folder>

Copies shared files from a finished game (Deep Earth) and writes the rest from games.json."""
import json, pathlib, shutil, sys
slug, out, tpl = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
g = next(x for x in json.loads((pathlib.Path(__file__).parent.parent / "games.json").read_text()) if x["slug"] == slug)
pkg = "com.baniantree." + slug.replace("-", "")
for d in ["scenes", "scripts", "assets", "animations", "audio", "shaders", "resources", "configurations", "localization", "tests", "tools", "documentation", "asset-prompts"]:
    (out / d).mkdir(parents=True, exist_ok=True); (out / d / ".gitkeep").touch()
for f in ["LICENSE", ".gitignore", "tools/sync_engine.sh", "engine.lock"]: shutil.copy(tpl / f, out / f)
for d in [".github", ".devcontainer", "addons"]: shutil.copytree(tpl / d, out / d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.uid", "__pycache__"))
w = lambda p, s: (out / p).write_text(s)
t = (out / ".devcontainer/devcontainer.json"); t.write_text(t.read_text().replace("Deep Earth", g["title"]))
# Android and web builds switch on when the game has something to play.
b = (out / ".github/workflows/build.yml"); b.write_text(b.read_text().replace("${{ github.event_name != 'pull_request' }}", "false"))
(out / ".github/workflows/release.yml").unlink()
w("configurations/game_info.json", json.dumps({"id": slug, "title": g["title"], "slug": slug, "order": g["order"], "tagline": g["tagline"], "category": "Progression Universe", "tags": g["tags"], "version": "0.0.0", "status": "planned", "android_package": pkg, "platforms": [], "languages": ["en"], "accessibility": []}, indent=1) + "\n")
w("localization/en.json", json.dumps({"app.name": g["title"], "app.tagline": g["tagline"], "app.planned": "This game has not been built yet."}, indent=1) + "\n")
w("project.godot", f'''config_version=5

[application]

config/name="{g["title"]}"
config/description="{g["tagline"]}"
config/version="0.0.0"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.7", "GL Compatibility")

[autoload]

BT="*res://addons/bt_engine/bt.gd"

[display]

window/size/viewport_width=720
window/size/viewport_height=1280
window/stretch/mode="canvas_items"
window/stretch/aspect="expand"
window/handheld/orientation=1

[rendering]

renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
textures/vram_compression/import_etc2_astc=true
textures/canvas_textures/default_texture_filter=2
''')
w("scenes/main.tscn", '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://scripts/main.gd" id="1"]\n[node name="Main" type="Control"]\nlayout_mode = 3\nanchors_preset = 15\nanchor_right = 1.0\nanchor_bottom = 1.0\nscript = ExtResource("1")\n')
w("scripts/main.gd", '''extends Control
## Placeholder screen. Replace it when development starts.

func _ready() -> void:
	var v := VBoxContainer.new()
	v.set_anchors_preset(PRESET_FULL_RECT)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(v)
	for line in [["app.name", 56], ["app.tagline", 26], ["app.planned", 22]]:
		var l := BTUI.label(BT.t(line[0]), line[1], Color.WHITE, true)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
''')
w("tests/run_tests.gd", 'extends SceneTree\nfunc _initialize() -> void:\n\tBTTest.run_suites(self, ["res://tests/test_project.gd"])\n')
w("tests/test_project.gd", '''extends BTTest

func test_info_matches_project() -> void:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://configurations/game_info.json"))
	eq(info.title, ProjectSettings.get_setting("application/config/name"))
	eq(info.version, ProjectSettings.get_setting("application/config/version"))
	var text: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://localization/en.json"))
	eq(text["app.name"], info.title)
''')
w("tests/smoke.gd", 'extends Node\nfunc _ready() -> void:\n\tvar main: Control = load("res://scenes/main.tscn").instantiate()\n\tadd_child(main)\n\tawait get_tree().process_frame\n\tvar ok := main.get_child_count() > 0\n\tprint("SMOKE ", "ok" if ok else "FAILED")\n\tget_tree().quit(0 if ok else 1)\n')
w("tests/smoke.tscn", '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://tests/smoke.gd" id="1"]\n[node name="Smoke" type="Node"]\nscript = ExtResource("1")\n')
w("ASSET_LICENSES.md", "# Asset licences\n\nNo assets yet. Every folder under `assets/`, `audio/` and `animations/` needs a row here before CI accepts it.\n\n| Files | Source | Licence | Credit needed |\n|---|---|---|---|\n")
w("CHANGELOG.md", "# Changelog\n\n## Unreleased\nRepository structure only.\n")
w("IMPLEMENTATION_STATUS.md", f"# Implementation status\n\n**Planned. Nothing is playable yet.** This is number {g['order']} of 15 in the development order.\n\n| Area | State |\n|---|---|\n| Repository, checks, engine pin | Done |\n| Game design | First outline in `documentation/design.md` |\n| Gameplay, art, sound | Not started |\n| Android, web and iOS builds | Not started |\n")
w("documentation/design.md", f"# {g['title']}: first outline\n\n{g['tagline']}\n\n## Core loop\n{g['loop']}\n\n## The long climb\n{g['climb']}\n\n## What makes it different\n{g['twist']}\n")
w("README.md", f"# {g['title']}\n\n{g['tagline']}\n\nStatus: **planned**, number {g['order']} of 15. There is nothing to play yet. See [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) and the [first outline](documentation/design.md).\n\nPart of [BanianTree Games](https://github.com/tgopinath1992/baniantree-game-management). Built with Godot 4.7.2 and the shared [engine](https://github.com/tgopinath1992/baniantree-game-engine), pinned by `engine.lock`.\n\n    godot --headless --path . --import\n    godot --headless --path . -s tests/run_tests.gd\n")
