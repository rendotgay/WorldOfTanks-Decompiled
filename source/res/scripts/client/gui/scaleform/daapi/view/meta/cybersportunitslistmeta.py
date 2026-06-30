# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/CyberSportUnitsListMeta.py
# Compiled at: 2013-10-31 10:54:44
from gui.Scaleform.daapi.view.lobby.cyberSport.CyberSportBaseView import CyberSportBaseView

class CyberSportUnitsListMeta(CyberSportBaseView):

    def getTeamData(self, index):
        self._printOverrideError('getTeamData')

    def refreshTeams(self):
        self._printOverrideError('refreshTeams')

    def filterVehicles(self):
        self._printOverrideError('filterVehicles')

    def loadPrevious(self):
        self._printOverrideError('loadPrevious')

    def loadNext(self):
        self._printOverrideError('loadNext')

    def as_setSelectedUnitIdxS(self, index):
        return self.flashObject.as_setSelectedUnitIdx(index) if self._isDAAPIInited() else None

    def as_setSearchResultTextS(self, text):
        return self.flashObject.as_setSearchResultText(text) if self._isDAAPIInited() else None

    def as_setSelectedVehiclesInfoS(self, infoText, selectedVehiclesCount):
        return self.flashObject.as_setSelectedVehiclesInfo(infoText, selectedVehiclesCount) if self._isDAAPIInited() else None

    def as_setRefreshCoolDownS(self, value):
        return self.flashObject.as_setRefreshCoolDown(value) if self._isDAAPIInited() else None

    def as_selectUnitInListS(self, unitID):
        return self.flashObject.as_selectUnitInList(unitID) if self._isDAAPIInited() else None

    def as_updateNavigationBlockS(self, value):
        return self.flashObject.as_updateNavigationBlock(value) if self._isDAAPIInited() else None

    def as_getSearchDPS(self):
        return self.flashObject.as_getSearchDP() if self._isDAAPIInited() else None