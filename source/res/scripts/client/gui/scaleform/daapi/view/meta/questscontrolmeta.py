# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/QuestsControlMeta.py
# Compiled at: 2013-07-29 16:18:54
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class QuestsControlMeta(DAAPIModule):

    def showQuestsWindow(self):
        self._printOverrideError('showQuestsWindow')

    def as_highlightControlS(self):
        return self.flashObject.as_highlightControl() if self._isDAAPIInited() else None

    def as_resetControlS(self):
        return self.flashObject.as_resetControl() if self._isDAAPIInited() else None