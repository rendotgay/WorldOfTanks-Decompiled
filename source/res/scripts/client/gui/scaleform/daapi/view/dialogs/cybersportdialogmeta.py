# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/dialogs/CyberSportDialogMeta.py
# Compiled at: 2014-01-22 05:58:21
from gui.Scaleform.daapi.view.dialogs import I18nDialogMeta
from gui.shared.events import ShowDialogEvent
from gui.Scaleform.genConsts.CYBER_SPORT_ALIASES import CYBER_SPORT_ALIASES
from gui.Scaleform.framework.ScopeTemplates import VIEW_SCOPE, SimpleScope

class CyberSportDialogMeta(I18nDialogMeta):
    UNIT_VIEW_SCOPE = SimpleScope(CYBER_SPORT_ALIASES.UNIT_VIEW_PY, VIEW_SCOPE)

    def __init__(self, meta):
        super(CyberSportDialogMeta, self).__init__('', None, meta=meta)
        return

    def getEventType(self):
        return ShowDialogEvent.SHOW_CYBER_SPORT_DIALOG

    def getViewScopeType(self):
        return self.UNIT_VIEW_SCOPE