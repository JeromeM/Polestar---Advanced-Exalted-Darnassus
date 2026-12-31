# Darnassus Exalted - Polestar Guide

A guide pack for [Polestar](https://www.curseforge.com/wow/addons/polestar) that takes level 60
Alliance characters to Exalted with Darnassus, on World of Warcraft: Forever.

**Requires Polestar 0.5.1 or later.** See the [full description](docs/curseforge/description.md)
and the [changelog](CHANGELOG.md).

## Install

Unzip a [release](../../releases) into `Interface/AddOns`, next to Polestar, and restart the game.

## Report a mistake

Open an issue with the quest name, or the guide and step number.

## Repository

- `DarnassusRep_Polestar/`: the addon. Its Lua files are generated: change `tools/`, not them.
- `tools/`: the Python generator. It reads Polestar and Questie from a local install
  (`WOW_ADDONS` sets the AddOns folder), so it does not run in CI.
- `scripts/check.py`: checks run on every push. `scripts/package.sh`: builds the zip.
- `scripts/release.sh X.Y.Z`: dates the changelog, commits, tags and pushes. The tag publishes
  to GitHub Releases and CurseForge; nothing else does.

## License

GPL-3.0-only. Credits are in [CREDITS.md](DarnassusRep_Polestar/CREDITS.md).
