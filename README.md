# Project Booby
## Alternate English Dub Restoration for Ace Combat 5

A standalone mod restoring the alternate English radio dialogue and matching subtitles from the PS4 release of Ace Combat 5.

Supports:
- [sal063's Ace-Combat-5-Static-recompilation](https://github.com/sal063/Ace-Combat-5-Static-recompilation) on Windows
- [Harold0777's eagle_five_recomp](https://github.com/Harold0777/eagle_five_recomp) on Linux


## Features

- Alternate English radio dialogue
- Matching alternate English subtitles
- EE-to-JE audio offset translation
- Native mod support without modifying the game executable
- User-provided PS4 assets with SHA-256 verification

## Current Version

**v0.4.0 (Experimental)**

The optimized installer validates 441 source files from the user's PS4 extraction and installs:

- 3 audio files
- 473 numeric DATA.PAC replacements
- 476 installed files total

Mission 1 has been tested successfully during the initial control section. Other missions have not yet been fully validated.

## Installation

Download the appropriate package from the GitHub Releases page:

- Alternate_English_Dub_Restoration_v0.4.0_Linux.zip
- Alternate_English_Dub_Restoration_v0.4.0_Windows.zip

Extract the archive and copy `alternate_english_dub_restoration` into the game's `mods` directory.

Run the included installer:

**Linux:** `Install_PS4_Assets_Linux.sh`

**Windows:** `Install_PS4_Assets_Windows.bat`

Provide the path to your extracted PS4 Ace Combat 5 package (`CUSA13351`).

The installer verifies the required assets and installs them into the mod's `files` directory.

## Requirements

- A compatible Ace Combat 5 static recompilation
- Python 3.9 or newer
- An extracted PS4 Ace Combat 5 package containing the required audio and radio resources

Encrypted PS4 PKG files are not supported.

## Source Code

- `src/`: Native audio-redirection source
- `installer/`: Cross-platform asset installer and launchers
- `manifests/`: SHA-256 verification and archive mapping metadata

## Copyright

This repository and its release packages do not contain copyrighted PS4 game assets.

Users must provide their own legally obtained and extracted PS4 game data.

Do not redistribute extracted PS4 audio, subtitles, or other copyrighted game resources with this mod.

## Compatibility

The mod has been tested in Mission 1 on Linux and Windows.

Full-game compatibility remains under testing.
