# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/HangarMeta.py
# Compiled at: 2014-01-14 10:44:31
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class HangarMeta(DAAPIModule):

    def onEscape(self):
        self._printOverrideError('onEscape')

    def checkMoney(self):
        self._printOverrideError('checkMoney')

    def showHelpLayout(self):
        self._printOverrideError('showHelpLayout')

    def closeHelpLayout(self):
        self._printOverrideError('closeHelpLayout')

    def toggleGUIEditor(self):
        self._printOverrideError('toggleGUIEditor')

    def as_readyToFightS(self, ready, hangarMessageText, stateLevel, hasVehicle, isSquad, isCrewFull, isInHangar, isBroken, isDisabledInRoaming):
        return self.flashObject.as_readyToFight(ready, hangarMessageText, stateLevel, hasVehicle, isSquad, isCrewFull, isInHangar, isBroken, isDisabledInRoaming) if self._isDAAPIInited() else None

    def as_showHelpLayoutS(self):
        return self.flashObject.as_showHelpLayout() if self._isDAAPIInited() else None

    def as_closeHelpLayoutS(self):
        return self.flashObject.as_closeHelpLayout() if self._isDAAPIInited() else None

    def as_setIsIGRS(self, value, text):
        return self.flashObject.as_setIsIGR(value, text) if self._isDAAPIInited() else None