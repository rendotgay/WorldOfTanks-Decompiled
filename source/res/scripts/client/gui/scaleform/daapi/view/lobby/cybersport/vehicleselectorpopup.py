# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/VehicleSelectorPopup.py
# Compiled at: 2013-12-18 09:16:28
from account_helpers.AccountSettings import AccountSettings
from gui.Scaleform.daapi.view.lobby.cyberSport.VehicleSelectorBase import VehicleSelectorBase
from gui.Scaleform.daapi.view.lobby.cyberSport.vo_conterters import makeVehicleVO
from gui.Scaleform.daapi.view.meta.VehicleSelectorPopupMeta import VehicleSelectorPopupMeta
from gui.Scaleform.framework.entities.abstract.AbstractWindowView import AbstractWindowView
from gui.Scaleform.framework.entities.View import View
from gui.shared.ItemsCache import g_itemsCache, REQ_CRITERIA
from gui.shared.events import CSVehicleSelectEvent, HideWindowEvent

class VehicleSelectorPopup(View, VehicleSelectorPopupMeta, AbstractWindowView, VehicleSelectorBase):

    def __init__(self, ctx):
        super(VehicleSelectorPopup, self).__init__()
        assert 'section' in ctx, 'Section is required to show selector popup'
        self.__isMultiSelect = ctx.get('isMultiSelect', False)
        self.__infoText = ctx.get('infoText', '')
        self.__section = ctx.get('section')
        self.__vehicles = ctx.get('vehicles')
        self.__selectedVehicles = ctx.get('selectedVehicles')
        self.showNotReadyVehicles = ctx.get('showNotReady', True)

    def _populate(self):
        super(VehicleSelectorPopup, self)._populate()
        self.addListener(HideWindowEvent.HIDE_VEHICLE_SELECTOR_WINDOW, self.onWindowForceClose)
        self.initFilters()
        self.updateData()
        self.as_setListModeS(self.__isMultiSelect)
        self.as_setInfoTextS(self.__infoText)

    def _dispose(self):
        self.removeListener(HideWindowEvent.HIDE_VEHICLE_SELECTOR_WINDOW, self.onWindowForceClose)
        currentFilters = self.getFilters()
        if currentFilters:
            filters = {'nation': currentFilters['nation'],
             'vehicleType': currentFilters['vehicleType'],
             'isMain': currentFilters['isMain'],
             'level': currentFilters['level']}
            AccountSettings.setFilter(self.__section, filters)
        super(VehicleSelectorPopup, self)._dispose()

    def onWindowForceClose(self, _):
        self.destroy()

    def onWindowClose(self):
        self.destroy()

    def onSelectVehicles(self, items):
        self.fireEvent(CSVehicleSelectEvent(CSVehicleSelectEvent.VEHICLE_SELECTED, items))
        self.onWindowClose()

    def onFiltersUpdate(self, nation, vehicleType, isMain, level):
        self._updateFilter(nation, vehicleType, isMain, level)
        self.updateData()

    def initFilters(self):
        filters = AccountSettings.getFilter(self.__section)
        self.as_setFiltersDataS(self._initFilter(**filters))

    def updateData(self):
        if self.__vehicles is None:
            vehicles = self._updateData(g_itemsCache.items.getVehicles(REQ_CRITERIA.INVENTORY))
        else:
            vehicles = self._updateData(self.__vehicles)
        if self.__selectedVehicles is not None:
            vehicleGetter = g_itemsCache.items.getItemByCD
            selected = [ makeVehicleVO(vehicleGetter(int(item))) for item in self.__selectedVehicles ]
        else:
            selected = None
        self.as_setListDataS(vehicles, selected)
        return

    def selectClick(self):
        pass