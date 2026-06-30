# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/hangar/AmmunitionPanel.py
# Compiled at: 2014-02-03 02:56:24
from CurrentVehicle import g_currentVehicle
from adisp import process
from debug_utils import LOG_DEBUG, LOG_ERROR
from gui import SystemMessages
from gui.Scaleform.Waiting import Waiting
from gui.Scaleform.daapi.view.meta.AmmunitionPanelMeta import AmmunitionPanelMeta
from gui.Scaleform.framework import AppRef
from gui.shared.event_bus import EVENT_BUS_SCOPE
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_INDICES, GUI_ITEM_TYPE_NAMES
from gui.shared.gui_items.processors.module import ModuleBuyer, getInstallerProcessor
from gui.shared.gui_items.processors.vehicle import tryToLoadDefaultShellsLayout
from gui.shared.utils import EXTRA_MODULE_INFO, CLIP_ICON_PATH
from gui.shared.utils.requesters import REQ_CRITERIA
from gui.shared import events, g_itemsCache
from gui.shared.events import ShowWindowEvent, LoadEvent, LobbySimpleEvent
from gui.Scaleform.locale.MENU import MENU
from gui.Scaleform.locale.ITEM_TYPES import ITEM_TYPES
from items import ITEM_TYPE_NAMES

class AmmunitionPanel(AmmunitionPanelMeta, AppRef):
    __FITTING_SLOTS = (GUI_ITEM_TYPE_NAMES[2],
     GUI_ITEM_TYPE_NAMES[3],
     GUI_ITEM_TYPE_NAMES[4],
     GUI_ITEM_TYPE_NAMES[5],
     GUI_ITEM_TYPE_NAMES[7],
     GUI_ITEM_TYPE_NAMES[9],
     GUI_ITEM_TYPE_NAMES[11])
    __ARTEFACTS_SLOTS = (GUI_ITEM_TYPE_NAMES[9], GUI_ITEM_TYPE_NAMES[11])

    def _populate(self):
        super(AmmunitionPanel, self)._populate()
        self.update()

    def update(self):
        self.__updateAmmo()
        if g_currentVehicle.isPresent():
            vehicle = g_currentVehicle.item
            self.as_setVehicleHasTurretS(vehicle.hasTurrets)
            for type in AmmunitionPanel.__FITTING_SLOTS:
                data = g_itemsCache.items.getItems(GUI_ITEM_TYPE_INDICES[type], REQ_CRITERIA.VEHICLE.SUITABLE([vehicle], [GUI_ITEM_TYPE_INDICES[type]])).values()
                data.sort(reverse=True)
                if type in AmmunitionPanel.__ARTEFACTS_SLOTS:
                    dataProvider = [[], [], []]
                else:
                    dataProvider = []
                for module in data:
                    price = module.buyPrice
                    defaultPrice = module.defaultPrice
                    moduleData = {'id': str(module.intCD),
                     'type': type,
                     'name': module.userName,
                     'desc': module.getShortInfo(),
                     'target': module.getTarget(vehicle),
                     'price': price[0] if price[1] == 0 else price[1],
                     'defPrice': defaultPrice[0] if defaultPrice[1] == 0 else defaultPrice[1],
                     'currency': 'credits' if price[1] == 0 else 'gold',
                     'icon': module.icon if type in AmmunitionPanel.__ARTEFACTS_SLOTS else module.level,
                     'actionPrc': module.actionPrc}
                    if type == ITEM_TYPE_NAMES[4]:
                        if module.isClipGun(vehicle.descriptor):
                            moduleData[EXTRA_MODULE_INFO] = CLIP_ICON_PATH
                    else:
                        isFit, reason = True, ''
                        if not module.isInInventory:
                            isFit, reason = module.mayPurchase(g_itemsCache.items.stats.money)
                        if type in AmmunitionPanel.__ARTEFACTS_SLOTS:
                            moduleData['removable'] = module.isRemovable
                            for i in xrange(3):
                                md = moduleData.copy()
                                if isFit:
                                    isFit, reason = module.mayInstall(vehicle, i)
                                else:
                                    isCurrent = module.isInstalled(vehicle, i)
                                    if md.get('target') == 1:
                                        md['status'] = MENU.MODULEFITS_WRONG_SLOT if not isCurrent else self.__getStatus(reason)
                                        md['isSelected'] = isCurrent
                                    else:
                                        md['status'] = self.__getStatus(reason)
                                        md['isSelected'] = False
                                    md['slotIndex'] = i
                                    dataProvider[i].append(md)

                        if isFit:
                            isFit, reason = module.mayInstall(vehicle)
                        else:
                            moduleData['removable'] = True
                            moduleData['isSelected'] = moduleData.get('target') == 1
                            moduleData['status'] = self.__getStatus(reason)
                            dataProvider.append(moduleData)

                self.as_setDataS(dataProvider, type)

    def __updateAmmo(self):
        ammo = {'gunName': '',
         'maxAmmo': 0,
         'defaultAmmoCount': 0,
         'vehicleLocked': True,
         'stateMsg': '',
         'stateLevel': 'info',
         'shells': [],
         'stateWarning': 0}
        if g_currentVehicle.isPresent():
            vehicle = g_currentVehicle.item
            default_ammo_count = 0
            default_ammo = dict(((s.intCD, s.defaultCount) for s in vehicle.shells))
            stateWarning = vehicle.isBroken or not vehicle.isAmmoFull or not g_currentVehicle.isAutoLoadFull() or not g_currentVehicle.isAutoEquipFull()
            for compactDescr, count in default_ammo.iteritems():
                default_ammo_count += count

            msg, msgLvl = g_currentVehicle.getHangarMessage()
            ammo.update({'gunName': vehicle.gun.longUserName,
             'maxAmmo': vehicle.ammoMaxSize,
             'defaultAmmoCount': default_ammo_count,
             'vehicleLocked': g_currentVehicle.isLocked(),
             'stateMsg': msg,
             'stateLevel': msgLvl,
             'stateWarning': int(stateWarning)})
            shells = ammo.get('shells')
            for shell in vehicle.shells:
                shells.append({'id': str(shell.intCD),
                 'type': shell.type,
                 'label': ITEM_TYPES.shell_kindsabbreviation(shell.type),
                 'icon': '../maps/icons/ammopanel/ammo/%s' % shell.descriptor['icon'][0],
                 'count': shell.count})

        self.as_setAmmoS(ammo)

    def showTechnicalMaintenance(self):
        self.fireEvent(ShowWindowEvent(ShowWindowEvent.SHOW_TECHNICAL_MAINTENANCE))

    def showCustomization(self):
        self.fireEvent(LoadEvent(LoadEvent.LOAD_CUSTOMIZATION), EVENT_BUS_SCOPE.LOBBY)

    def highlightParams(self, type):
        self.fireEvent(LobbySimpleEvent(LobbySimpleEvent.HIGHLIGHT_TANK_PARAMS, {'type': type}), EVENT_BUS_SCOPE.LOBBY)

    def showModuleInfo(self, moduleId):
        if moduleId is None:
            return LOG_ERROR('There is error while attempting to show module info window: ', str(moduleId))
        else:
            self.fireEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_MODULE_INFO_WINDOW, {'moduleCompactDescr': str(moduleId),
             'vehicleDescr': g_currentVehicle.item.descriptor}))
            return

    @process
    def setVehicleModule(self, newId, slotIdx, oldId, isRemove):
        isUseGold = isRemove and oldId is not None
        vehicle = g_currentVehicle.item
        newComponentItem = g_itemsCache.items.getItemByCD(int(newId))
        if newComponentItem is None:
            return
        else:
            oldComponentItem = None
            if oldId:
                oldComponentItem = g_itemsCache.items.getItemByCD(int(oldId))
            if not isRemove and oldComponentItem and oldComponentItem.itemTypeID == GUI_ITEM_TYPE.OPTIONALDEVICE:
                result = yield getInstallerProcessor(vehicle, oldComponentItem, slotIdx, False, True).request()
                if result and result.auxData:
                    for m in result.auxData:
                        SystemMessages.g_instance.pushI18nMessage(m.userMsg, type=m.sysMsgType)

                if result and len(result.userMsg):
                    SystemMessages.g_instance.pushI18nMessage(result.userMsg, type=result.sysMsgType)
                if not result.success:
                    return
            conflictedEqs = newComponentItem.getConflictedEquipments(vehicle)
            if not newComponentItem.isInInventory and not isRemove:
                Waiting.show('buyItem')
                buyResult = yield ModuleBuyer(newComponentItem, count=1, buyForCredits=True, conflictedEqs=conflictedEqs, install=True).request()
                Waiting.hide('buyItem')
                if len(buyResult.userMsg):
                    SystemMessages.g_instance.pushI18nMessage(buyResult.userMsg, type=buyResult.sysMsgType)
                if buyResult.success:
                    newComponentItem = g_itemsCache.items.getItemByCD(int(newId))
                else:
                    return
            Waiting.show('applyModule')
            result = yield getInstallerProcessor(vehicle, newComponentItem, slotIdx, not isRemove, isUseGold, conflictedEqs).request()
            if result and result.auxData:
                for m in result.auxData:
                    SystemMessages.g_instance.pushI18nMessage(m.userMsg, type=m.sysMsgType)

            if result and len(result.userMsg):
                SystemMessages.g_instance.pushI18nMessage(result.userMsg, type=result.sysMsgType)
            if result.success and newComponentItem.itemTypeID in (GUI_ITEM_TYPE.TURRET, GUI_ITEM_TYPE.GUN):
                vehicle = g_itemsCache.items.getItemByCD(vehicle.intCD)
                tryToLoadDefaultShellsLayout(vehicle)
            Waiting.hide('applyModule')
            return

    def __getStatus(self, reason):
        return '#menu:moduleFits/' + reason.replace(' ', '_') if reason is not None else ''