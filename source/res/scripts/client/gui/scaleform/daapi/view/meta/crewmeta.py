# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/CrewMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class CrewMeta(DAAPIModule):

    def onShowRecruitWindowClick(self, rendererData, menuEnabled):
        self._printOverrideError('onShowRecruitWindowClick')

    def unloadTankman(self, tankmanID):
        self._printOverrideError('unloadTankman')

    def unloadAllTankman(self):
        self._printOverrideError('unloadAllTankman')

    def equipTankman(self, tankmanID, slot):
        self._printOverrideError('equipTankman')

    def openPersonalCase(self, value, tabNumber):
        self._printOverrideError('openPersonalCase')

    def updateTankmen(self):
        self._printOverrideError('updateTankmen')

    def as_tankmenResponseS(self, roles, tankmen):
        return self.flashObject.as_tankmenResponse(roles, tankmen) if self._isDAAPIInited() else None