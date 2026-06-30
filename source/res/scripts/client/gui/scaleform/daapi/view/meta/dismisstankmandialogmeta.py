# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/DismissTankmanDialogMeta.py
# Compiled at: 2013-08-05 10:41:20
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class DismissTankmanDialogMeta(DAAPIModule):

    def sendControlNumber(self, value):
        self._printOverrideError('sendControlNumber')

    def as_enabledButtonS(self, value):
        return self.flashObject.as_enabledButton(value) if self._isDAAPIInited() else None

    def as_tankManS(self, value):
        return self.flashObject.as_tankMan(value) if self._isDAAPIInited() else None

    def as_setQuestionForUserS(self, value):
        return self.flashObject.as_setQuestionForUser(value) if self._isDAAPIInited() else None

    def as_controlTextInputS(self, value):
        return self.flashObject.as_controlTextInput(value) if self._isDAAPIInited() else None