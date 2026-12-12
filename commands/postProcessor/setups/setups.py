from __future__ import annotations

from .setups_context import SetupsContext


def _log(message: str) -> None:
    from ....lib.fusionAddInUtils.general_utils import Utils

    Utils.log(message)

def get_wcs_alignment_issues(ctx: SetupsContext) -> tuple[bool, list[str], list[str]]:
    misalignedOrigin = []
    misalignedXAxis = []
    first = None
    for setup in ctx.selected:
        if first is None:
            first = setup
        else:
            if not first.origin.isEqualTo(setup.origin):
                misalignedOrigin.append(setup.name)
            if not first.x_normal.isParallelTo(setup.x_normal):
                misalignedXAxis.append(setup.name)
    return (len(misalignedOrigin) + len(misalignedXAxis) == 0, misalignedOrigin, misalignedXAxis)

def work_offset_code(offset: int) -> str:
    """G-code a Fusion work offset number selects; 0 is the default, G54."""
    if offset <= 1:
        return "G54"
    if offset <= 6:
        return f"G{53 + offset}"
    return f"G54.1 P{offset - 6}"

def get_work_offset_issues(ctx: SetupsContext) -> list[tuple[str, str]]:
    """Setups and their work offsets when omitting offsets would change where they run.

    Returns an empty list when every selected setup uses the default
    work offset (G54), or when no offset can be read.
    """
    offsets = [
        (setup.name, work_offset_code(offset))
        for setup in ctx.selected
        if (offset := getattr(setup, "work_offset", None)) is not None
    ]
    if all(code == "G54" for _, code in offsets):
        return []
    return offsets

def a_axis_rotation_required(ctx: SetupsContext) -> tuple[bool, list[tuple[str, float]]]:
    needsRotation = []
    first = None
    for setup in ctx.selected:
        if first is None:
            first = setup
        else:
            signed_angle = round(first.rotation_relative_to_degrees(setup), 3)
            if signed_angle != 0:
                needsRotation.append((setup.name, signed_angle))
                _log(f"Setups: WCS needs rotation: {signed_angle} degrees difference.")
    return (len(needsRotation) != 0, needsRotation)
