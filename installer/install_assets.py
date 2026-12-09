#!/usr/bin/env python3
"""Alternate English Dub Restoration asset installer."""

import argparse
import hashlib
import json
import shutil
import sys
import uuid
from pathlib import Path

MOD_DIR = Path(__file__).resolve().parent
MANIFEST = MOD_DIR / "assets_manifest.json"
DESTINATION = MOD_DIR / "files"


def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def safe_path(root, relative):
    path = Path(relative)

    if path.is_absolute() or not path.parts:
        raise ValueError(f"Invalid manifest path: {relative}")

    if any(part in (".", "..") for part in path.parts):
        raise ValueError(f"Unsafe manifest path: {relative}")

    result = root / path

    if not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes its directory: {relative}")

    return result


def load_manifest():
    with MANIFEST.open("r", encoding="utf-8") as stream:
        manifest = json.load(stream)

    files = manifest["files"]

    if not isinstance(files, list) or not files:
        raise ValueError("Asset manifest is empty or invalid")

    destinations = set()

    for entry in files:
        for key in ("source", "destination", "size", "sha256"):
            if key not in entry:
                raise ValueError(f"Missing manifest field: {key}")

        destination = entry["destination"]

        if destination in destinations:
            raise ValueError(f"Duplicate destination: {destination}")

        destinations.add(destination)

        if not isinstance(entry["size"], int) or entry["size"] < 0:
            raise ValueError(f"Invalid size: {destination}")

        digest = entry["sha256"]

        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"Invalid SHA-256: {destination}")

    return files


def validate_source(source, files):
    print("\nValidating PS4 assets...")

    errors = []

    for index, entry in enumerate(files, 1):
        path = safe_path(source, entry["source"])

        if not path.is_file():
            errors.append(f"Missing: {entry['source']}")

        elif path.stat().st_size != entry["size"]:
            errors.append(f"Incorrect size: {entry['source']}")

        elif sha256(path) != entry["sha256"]:
            errors.append(f"SHA-256 mismatch: {entry['source']}")

        if index % 100 == 0 or index == len(files):
            print(f"\rValidated {index}/{len(files)}", end="", flush=True)

    print()

    if errors:
        print(f"\nValidation failed: {len(errors)} problem(s)")

        for error in errors[:25]:
            print("  " + error)

        if len(errors) > 25:
            print(f"  ...and {len(errors) - 25} more")

        return False

    print("All source assets verified successfully.")
    return True


def install(source, files):
    token = uuid.uuid4().hex[:12]

    staging = MOD_DIR / f".assets_staging_{token}"
    backup = MOD_DIR / f".assets_previous_{token}"

    old_moved = False
    new_installed = False

    try:
        staging.mkdir()

        mapping_file = MOD_DIR / "radio_archive_mappings_validated.json"

        with mapping_file.open("r", encoding="utf-8") as stream:
            mapping_data = json.load(stream)

        mappings = mapping_data["mappings"]
        mapped_sources = {m["source"] for m in mappings}

        print("\nCopying verified assets...")

        for index, entry in enumerate(files, 1):
            if entry["source"] in mapped_sources:
                continue

            src = safe_path(source, entry["source"])
            dst = safe_path(staging, entry["destination"])

            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)

            if dst.stat().st_size != entry["size"]:
                raise IOError(f"Staged file size mismatch: {entry['destination']}")

            if sha256(dst) != entry["sha256"]:
                raise IOError(f"Staged SHA-256 mismatch: {entry['destination']}")

            if index % 100 == 0 or index == len(files):
                print(f"\rCopied {index}/{len(files)}", end="", flush=True)

        print("\nInstalling numeric DATA.PAC mappings...")

        verified = {
            entry["source"]: entry
            for entry in files
        }

        destinations = {
            entry["destination"]
            for entry in files
        }

        for index, mapping in enumerate(mappings, 1):
            source_name = mapping["source"]
            destination_name = mapping["destination"]

            if source_name not in verified:
                raise ValueError(
                    f"Unverified mapping source: {source_name}"
                )

            if destination_name in destinations:
                raise ValueError(
                    f"Duplicate installation destination: {destination_name}"
                )

            destinations.add(destination_name)

            entry = verified[source_name]

            src = safe_path(source, source_name)
            dst = safe_path(staging, destination_name)

            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)

            if dst.stat().st_size != entry["size"]:
                raise IOError(
                    f"Mapped file size mismatch: {destination_name}"
                )

            if sha256(dst) != entry["sha256"]:
                raise IOError(
                    f"Mapped SHA-256 mismatch: {destination_name}"
                )

            if index % 100 == 0 or index == len(mappings):
                print(
                    f"\rMapped {index}/{len(mappings)}",
                    end="",
                    flush=True
                )

        print("\nStaging complete.")

        if DESTINATION.exists() or DESTINATION.is_symlink():
            if DESTINATION.is_symlink() or not DESTINATION.is_dir():
                raise RuntimeError("Existing files path is not a normal directory")

            DESTINATION.rename(backup)
            old_moved = True

        staging.rename(DESTINATION)
        new_installed = True

        print("\nInstallation successful.")

        if old_moved:
            try:
                shutil.rmtree(backup)
            except OSError as exc:
                print(f"Warning: previous assets remain at {backup}: {exc}")

        installed_count = len(files) - len(mapped_sources) + len(mappings)

        print(f"Verified PS4 source files: {len(files)}")
        print(f"Numeric DATA.PAC replacements: {len(mappings)}")
        print(f"Total installed files: {installed_count}")
        print("Installed into:")
        print(DESTINATION)

    except Exception:
        if old_moved and not new_installed:
            backup.rename(DESTINATION)

        raise

    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main():
    parser = argparse.ArgumentParser(
        description="Install Alternate English Dub Restoration PS4 assets"
    )

    parser.add_argument(
        "source",
        nargs="?",
        help="Path to extracted CUSA13351 directory"
    )

    args = parser.parse_args()

    print("Alternate English Dub Restoration")
    print("PS4 Asset Installer v0.1.0")
    print("--------------------------------")

    if args.source:
        source = Path(args.source).expanduser().resolve()
    else:
        value = input("\nPath to extracted CUSA13351 directory: ").strip()
        source = Path(value.strip('"').strip("'")).expanduser().resolve()

    if not source.is_dir():
        print("Error: Source directory does not exist.")
        return 1

    if not MANIFEST.is_file():
        print("Error: assets_manifest.json is missing.")
        return 1

    files = load_manifest()

    print(f"\nSource: {source}")
    print(f"Required files: {len(files)}")

    if not validate_source(source, files):
        print("\nNo installed assets were changed.")
        return 1

    answer = input("\nInstall verified assets? [y/N]: ").strip().lower()

    if answer not in ("y", "yes"):
        print("Installation canceled.")
        return 0

    install(source, files)

    print("\nAlternate English Dub Restoration is ready.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(f"\nInstallation failed: {exc}")
        sys.exit(1)
