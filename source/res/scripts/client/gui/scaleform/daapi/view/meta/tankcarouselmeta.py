# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/TankCarouselMeta.py
# Compiled at: 2014-01-13 09:33:54
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class TankCarouselMeta(DAAPIModule):

    def showVehicleInfo(self, vehicleId):
        self._printOverrideError('showVehicleInfo')

    def toResearch(self, compactDescr):
        self._printOverrideError('toResearch')

    def vehicleSell(self, inventoryId):
        self._printOverrideError('vehicleSell')

    def vehicleChange(self, vehicleInventoryId):
        self._printOverrideError('vehicleChange')

    def buySlot(self):
        self._printOverrideError('buySlot')

    def buyTankClick(self):
        self._printOverrideError('buyTankClick')

    def setVehiclesFilter(self, nation, tankType, ready):
        self._printOverrideError('setVehiclesFilter')

    def favoriteVehicle(self, compact, isFavorite):
        self._printOverrideError('favoriteVehicle')

    def showVehicleStats(self, compact):
        self._printOverrideError('showVehicleStats')

    def getVehicleTypeProvider(self):
        self._printOverrideError('getVehicleTypeProvider')

    def as_setCarouselFilterS(self, filter):
        return self.flashObject.as_setCarouselFilter(filter) if self._isDAAPIInited() else None

    def as_setParamsS(self, params):
        return self.flashObject.as_setParams(params) if self._isDAAPIInited() else None

    def as_updateVehiclesS(self, vehiclesData, isSet):
        return self.flashObject.as_updateVehicles(vehiclesData, isSet) if self._isDAAPIInited() else None

    def as_showVehiclesS(self, compactDescrList):
        return self.flashObject.as_showVehicles(compactDescrList) if self._isDAAPIInited() else None