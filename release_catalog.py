"""Reviewed release identities shared by the offline tools and installer.

The binary edit lists and their hashes remain in the expanded profiles. This
small catalog only maps an explicit release ID to its input, layout and names.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseSpec:
    version: str
    source_release: str
    profile_name: str
    source_archive: str
    source_sha256: tuple[str, ...]
    source_url: str
    input_dir: str
    output_dir: str
    runtime_archive: str
    sd_names: tuple[str, ...]
    upgrade_archive: str | None = None


_V040_SD = (
    "mods/MenuTouchFull.mod", "mods/LookPicker.mod", "mods/AspectCrop.mod",
    "mods/ShutterSound.mod", "ZVC/a7c_extra_11.bin",
)

RELEASES: dict[str, ReleaseSpec] = {
    "v0.4.0": ReleaseSpec(
        version="v0.4.0",
        source_release="waisiwei17/sony-a7c-open-plugin v0.4.0",
        profile_name="v0.4.0-fw203.json",
        source_archive="a7c-open-plugin-v0.4.0-sd-boot.zip",
        source_sha256=(
            "6647d712de4dbbe25ed249880e2997b2718224f436d36c4a0907b33a6c66c6aa",
            "db0f7108f0bef9a3743b6ea0897aa80dff4d24d480f01e8cb5a391721ef4ee09",
        ),
        source_url="https://github.com/waisiwei17/sony-a7c-open-plugin/releases/download/v0.4.0/a7c-open-plugin-v0.4.0-sd-boot.zip",
        input_dir="upstream",
        output_dir="output/v0.4.0-fw203-final",
        runtime_archive="A7C-v0.4.0-FW2.03-Runtime-SS001-Validated.zip",
        sd_names=_V040_SD,
    ),
    "v0.5.0": ReleaseSpec(
        version="v0.5.0",
        source_release="waisiwei17/sony-a7c-open-plugin v0.5.0",
        profile_name="v0.5.0-fw203.json",
        source_archive="a7c-open-plugin-v0.5.0-sd-boot.zip",
        source_sha256=("b7db2661487cbbc8dd762c192546bdae7268bc690041a7d4fbdff1fa210db0f3",),
        source_url="https://github.com/waisiwei17/sony-a7c-open-plugin/releases/download/v0.5.0/a7c-open-plugin-v0.5.0-sd-boot.zip",
        input_dir="upstream-v050",
        output_dir="output/v0.5.0-fw203-sc001-validated",
        runtime_archive="A7C-v0.5.0-FW2.03-Runtime-SC001-Candidate.zip",
        sd_names=_V040_SD + ("mods/ScreenCal.mod",),
        upgrade_archive="A7C-v0.5.0-FW2.03-ScreenCal-SC001-Short-Tested.zip",
    ),
}


def release_for_profile(profile: dict) -> ReleaseSpec:
    """Require the exact reviewed source-release identity, not a suffix guess."""
    source = profile.get("source_release")
    for spec in RELEASES.values():
        if source == spec.source_release:
            return spec
    raise ValueError(f"Unrecognized source release in profile: {source!r}")
