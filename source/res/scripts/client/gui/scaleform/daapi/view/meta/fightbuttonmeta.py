# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/FightButtonMeta.py
# Compiled at: 2013-11-11 03:27:14
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class FightButtonMeta(DAAPIModule):

    def fightClick(self, mapID, actionName):
        self._printOverrideError('fightClick')

    def fightSelectClick(self, actionName):
        self._printOverrideError('fightSelectClick')

    def demoClick(self):
        self._printOverrideError('demoClick')

    def as_disableFightButtonS(self, isDisabled, toolTip):
        return self.flashObject.as_disableFightButton(isDisabled, toolTip) if self._isDAAPIInited() else None

    def as_setFightButtonS(self, label, menu, fightTypes, disableDropDown):
        return self.flashObject.as_setFightButton(label, menu, fightTypes, disableDropDown) if self._isDAAPIInited() else None

    def as_setDemonstratorButtonS(self, isVisible):
        return self.flashObject.as_setDemonstratorButton(isVisible) if self._isDAAPIInited() else None

    def as_setCoolDownForReadyS(self, value):
        return self.flashObject.as_setCoolDownForReady(value) if self._isDAAPIInited() else None