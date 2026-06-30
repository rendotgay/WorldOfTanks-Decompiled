# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/CyberSportIntroMeta.py
# Compiled at: 2013-09-25 12:41:06
from gui.Scaleform.daapi.view.lobby.cyberSport.CyberSportBaseView import CyberSportBaseView

class CyberSportIntroMeta(CyberSportBaseView):

    def requestVehicleSelection(self):
        self._printOverrideError('requestVehicleSelection')

    def startAutoMatching(self):
        self._printOverrideError('startAutoMatching')

    def showSelectorPopup(self):
        self._printOverrideError('showSelectorPopup')

    def as_setSelectedVehiclesS(self, vehiclesData, infoText, hasReadyVehicles):
        return self.flashObject.as_setSelectedVehicles(vehiclesData, infoText, hasReadyVehicles) if self._isDAAPIInited() else None