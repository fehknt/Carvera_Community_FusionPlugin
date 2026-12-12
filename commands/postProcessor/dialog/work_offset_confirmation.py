from typing import Any, cast

from adsk.core import (
    DialogResults,
    LogLevels,
    MessageBoxButtonTypes,
    MessageBoxIconTypes,
)

from ....lib.fusionAddInUtils.general_utils import Utils


def confirm_omit_work_offset(ui: Any, offsets: list[tuple[str, str]]) -> bool:
    """Warn before omitting work offsets the selected setups rely on. True to continue."""
    if not offsets:
        return True
    Utils.log(f'PostDialog: Omitting work offsets, but setups use {offsets}.', LogLevels.WarningLogLevel)
    msg = '<i><u>Warning:</u></i><p>'
    msg += "Work offsets will be omitted from the output, but the selected setups use these work offsets:<p>"
    for setupName, code in offsets:
        msg += f"{setupName} ({code})<p>"
    msg += "The whole program will run in the work coordinate system that is active on the machine.<p>"
    msg += "Do NOT use the result from this plug-in unless you have personally verified that the result can be used.<p>"
    res = ui.messageBox(msg,
        "WARNING! Work offsets omitted",
        cast(MessageBoxButtonTypes, MessageBoxButtonTypes.OKCancelButtonType),
        cast(MessageBoxIconTypes, MessageBoxIconTypes.WarningIconType))
    if res != DialogResults.DialogOK:
        Utils.log('PostDialog: User cancelled operation due to omitted work offsets.', LogLevels.InfoLogLevel)
        return False
    return True
