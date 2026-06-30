# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/RosterSlotSettingsWindow.py
# Compiled at: 2013-12-18 09:16:28
from account_helpers.AccountSettings import AccountSettings
from gui.Scaleform.daapi.view.lobby.cyberSport.VehicleSelectorBase import VehicleSelectorBase
from gui.Scaleform.daapi.view.lobby.cyberSport.vo_conterters import makeVehicleVO
from gui.Scaleform.daapi.view.meta.RosterSlotSettingsWindowMeta import RosterSlotSettingsWindowMeta
from gui.Scaleform.framework.entities.abstract.AbstractWindowView import AbstractWindowView
from gui.Scaleform.framework.entities.View import View
from gui.shared.ItemsCache import g_itemsCache, REQ_CRITERIA
from gui.shared.events import CSRosterSlotSettingsWindow
__author__ = 'd_savitski'

class RosterSlotSettingsWindow(View, RosterSlotSettingsWindowMeta, AbstractWindowView, VehicleSelectorBase):

    def __init__(self, ctx):
        super(RosterSlotSettingsWindow, self).__init__()
        assert 'section' in ctx, 'Section is required to show selector popup'
        self.currentSlot = self.__makeCurrentSlotData(ctx.get('settings'))
        self.__section = ctx.get('section')

    def _populate(self):
        super(RosterSlotSettingsWindow, self)._populate()
        self.as_setDefaultDataS(self.currentSlot)
        self.slotSettings = None
        return

    def updateSlots(self, slots):
        self.as_setDefaultDataS(slots)

    def onFiltersUpdate(self, nation, vehicleType, isMain, level):
        self._updateFilter(nation, vehicleType, isMain, level)
        self.updateData()

    def updateData(self):
        result = self._updateData(g_itemsCache.items.getVehicles(~REQ_CRITERIA.SECRET))
        self.as_setListDataS(result)

    def getFilterData(self):
        filters = AccountSettings.getFilter(self.__section)
        filters['isMain'] = False
        result = self._initFilter(**filters)
        return result

    def submitButtonHandler(self, value):
        self.currentSlot = self.__makeCurrentSlotData(value)
        self.fireEvent(CSRosterSlotSettingsWindow(CSRosterSlotSettingsWindow.APPLY_SLOT_SETTINGS, self.currentSlot))
        self.onWindowClose()

    def __makeCurrentSlotData(self, value):
        currentSlot = [value[0], value[1]]
        data = value[2]
        if isinstance(data, long):
            currentSlot.append(makeVehicleVO(g_itemsCache.items.getItemByCD(int(data))))
        elif data is not None:
            if len(data.nationIDRange) == 0 and len(data.vTypeRange) == 0 and len(data.vLevelRange) == 0:
                currentSlot.append(None)
            else:
                currentSlot.append({'nationIDRange': data.nationIDRange,
                 'vTypeRange': data.vTypeRange,
                 'vLevelRange': data.vLevelRange})
        else:
            currentSlot.append(None)
        return currentSlot

    def cancelButtonHandler(self):
        self.onWindowClose()

    def onWindowClose(self):
        self.destroy()

    def _dispose(self):
        currentFilters = self.getFilters()
        if currentFilters:
            filters = {'nation': currentFilters['nation'],
             'vehicleType': currentFilters['vehicleType'],
             'isMain': currentFilters['isMain'],
             'level': currentFilters['level']}
            AccountSettings.setFilter(self.__section, filters)
        super(RosterSlotSettingsWindow, self)._dispose()
        self.currentSlot = None
        self.slotSettings = None
        return