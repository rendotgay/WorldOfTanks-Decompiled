# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/VehicleSelectorPopupMeta.py
# Compiled at: 2013-10-23 07:25:43
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class VehicleSelectorPopupMeta(DAAPIModule):

    def onFiltersUpdate(self, nation, vehicleType, isMain, level):
        self._printOverrideError('onFiltersUpdate')

    def onSelectVehicles(self, items):
        self._printOverrideError('onSelectVehicles')

    def as_setFiltersDataS(self, data):
        return self.flashObject.as_setFiltersData(data) if self._isDAAPIInited() else None

    def as_setListDataS(self, listData, selectedItems):
        return self.flashObject.as_setListData(listData, selectedItems) if self._isDAAPIInited() else None

    def as_setListModeS(self, isMultipleSelect):
        return self.flashObject.as_setListMode(isMultipleSelect) if self._isDAAPIInited() else None

    def as_setInfoTextS(self, text):
        return self.flashObject.as_setInfoText(text) if self._isDAAPIInited() else None