# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/hangar/Hangar.py
# Compiled at: 2014-01-22 09:50:02
import BigWorld
from CurrentVehicle import g_currentVehicle
from PlayerEvents import g_playerEvents
from adisp import process
from constants import IGR_TYPE
from gui import game_control, makeHtmlString, DialogsInterface
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.framework.managers.containers import POP_UP_CRITERIA
from gui.prb_control.prb_helpers import GlobalListener
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.Scaleform.framework import ViewTypes
from gui.Scaleform.Waiting import Waiting
from gui.Scaleform.daapi.view.meta.HangarMeta import HangarMeta
from gui.Scaleform.daapi import LobbySubView
from gui.shared import events, g_itemsCache
from gui.shared.ItemsCache import CACHE_SYNC_REASON
from gui.shared.event_bus import EVENT_BUS_SCOPE
from gui.shared.events import LobbySimpleEvent, ShowWindowEvent
from gui.shared.gui_items import GUI_ITEM_TYPE

class Hangar(LobbySubView, HangarMeta, GlobalListener):
    graphicsSettingsResetDialogShown = False

    class COMPONENTS:
        CAROUSEL = 'tankCarousel'
        PARAMS = 'params'
        CREW = 'crew'
        AMMO_PANEL = 'ammunitionPanel'
        RESEARCH_PANEL = 'researchPanel'
        TMEN_XP_PANEL = 'tmenXpPanel'

    def __init__(self):
        LobbySubView.__init__(self, 0)

    def _populate(self):
        LobbySubView._populate(self)
        g_playerEvents.onVehicleBecomeElite += self.__onVehicleBecomeElite
        g_playerEvents.onBattleResultsReceived += self.onFittingUpdate
        g_currentVehicle.onChanged += self.__onCurrentVehicleChanged
        game_control.g_instance.igr.onIgrTypeChanged += self.__onIgrTypeChanged
        self.startGlobalListening()
        game_control.g_instance.aogas.enableNotifyAccount()
        g_itemsCache.onSyncCompleted += self.onCacheResync
        g_clientUpdateManager.addCallbacks({'stats.credits': self.onFittingUpdate,
         'stats.gold': self.onFittingUpdate,
         'stats.vehicleSellsLeft': self.onFittingUpdate,
         'stats.slots': self.onFittingUpdate})
        self.__onIgrTypeChanged()
        self.__updateAll()
        self.__checkGraphicsSettingsToReset()

    def onEscape(self):
        dialogsContainer = self.app.containerManager.getContainer(ViewTypes.TOP_WINDOW)
        if not dialogsContainer.getView(criteria={POP_UP_CRITERIA.VIEW_ALIAS: VIEW_ALIAS.LOBBY_MENU}):
            self.fireEvent(events.ShowViewEvent(events.ShowViewEvent.SHOW_LOBBY_MENU), scope=EVENT_BUS_SCOPE.LOBBY)

    def showHelpLayout(self):
        containerManager = self.app.containerManager
        dialogsContainer = containerManager.getContainer(ViewTypes.TOP_WINDOW)
        windowsContainer = containerManager.getContainer(ViewTypes.WINDOW)
        if not dialogsContainer.getViewCount() and not windowsContainer.getViewCount():
            self.fireEvent(LobbySimpleEvent(LobbySimpleEvent.SHOW_HELPLAYOUT), scope=EVENT_BUS_SCOPE.LOBBY)
            self.as_showHelpLayoutS()

    def closeHelpLayout(self):
        self.fireEvent(LobbySimpleEvent(LobbySimpleEvent.CLOSE_HELPLAYOUT), scope=EVENT_BUS_SCOPE.LOBBY)
        self.as_closeHelpLayoutS()

    def toggleGUIEditor(self):
        self.app.toggleEditor()

    def _dispose(self):
        g_itemsCache.onSyncCompleted -= self.onCacheResync
        g_clientUpdateManager.removeObjectCallbacks(self)
        g_playerEvents.onVehicleBecomeElite -= self.__onVehicleBecomeElite
        g_playerEvents.onBattleResultsReceived -= self.onFittingUpdate
        g_currentVehicle.onChanged -= self.__onCurrentVehicleChanged
        game_control.g_instance.igr.onIgrTypeChanged -= self.__onIgrTypeChanged
        self.closeHelpLayout()
        self.stopGlobalListening()
        LobbySubView._dispose(self)

    def __updateAmmoPanel(self):
        if self.ammoPanel:
            self.ammoPanel.update()

    def __updateParams(self):
        if self.paramsPanel:
            self.paramsPanel.update()

    def __updateCarouselVehicles(self, vehicles=None):
        if self.tankCarousel is not None:
            self.tankCarousel.updateVehicles(vehicles)
        return

    def __updateCarouselParams(self):
        if self.tankCarousel is not None:
            self.tankCarousel.updateParams()
        return

    def __updateResearchPanel(self):
        panel = self.researchPanel
        if panel is not None:
            panel.onCurrentVehicleChanged()
        return

    def __updateCrew(self):
        if self.crewPanel is not None:
            self.crewPanel.updateTankmen()
        return

    @property
    def tankCarousel(self):
        return self.components.get(self.COMPONENTS.CAROUSEL)

    @property
    def ammoPanel(self):
        return self.components.get(self.COMPONENTS.AMMO_PANEL)

    @property
    def paramsPanel(self):
        return self.components.get(self.COMPONENTS.PARAMS)

    @property
    def crewPanel(self):
        return self.components.get(self.COMPONENTS.CREW)

    @property
    def researchPanel(self):
        return self.components.get(self.COMPONENTS.RESEARCH_PANEL)

    def onCacheResync(self, reason, diff):
        if reason == CACHE_SYNC_REASON.SHOP_RESYNC:
            self.__updateAll()
            return
        else:
            if reason in (CACHE_SYNC_REASON.STATS_RESYNC, CACHE_SYNC_REASON.INVENTORY_RESYNC):
                self.__updateCarouselParams()
            if diff is not None and GUI_ITEM_TYPE.VEHICLE in diff:
                self.__updateCarouselVehicles(diff.get(GUI_ITEM_TYPE.VEHICLE))
                self.__updateAmmoPanel()
                self.__updateState()
            return

    def onPlayerStateChanged(self, functional, roster, accountInfo):
        if accountInfo.isCurrentPlayer():
            self.__updateAmmoPanel()
            self.__updateState()

    def onUnitPlayerStateChanged(self, pInfo):
        if pInfo.isCurrentPlayer():
            self.__updateAmmoPanel()
            self.__updateState()

    def onPrbFunctionalInited(self):
        self.__updateAmmoPanel()
        self.__updateState()

    def onUnitFunctionalInited(self):
        self.__updateAmmoPanel()
        self.__updateState()

    def onPrbFunctionalFinished(self):
        self.__updateAmmoPanel()
        self.__updateState()

    def onUnitFunctionalFinished(self):
        self.__updateAmmoPanel()
        self.__updateState()

    def __onVehicleBecomeElite(self, vehTypeCompDescr):
        self.__updateCarouselVehicles([vehTypeCompDescr])

    def onFittingUpdate(self, *args):
        self.__updateAmmoPanel()
        self.__updateCarouselParams()

    def __updateAll(self):
        Waiting.show('updateVehicle')
        self.__updateAmmoPanel()
        self.__updateState()
        self.__updateCarouselVehicles()
        self.__updateCarouselParams()
        self.__updateParams()
        self.__updateResearchPanel()
        self.__updateCrew()
        Waiting.hide('updateVehicle')

    def __onCurrentVehicleChanged(self):
        Waiting.show('updateVehicle')
        self.__updateAmmoPanel()
        self.__updateState()
        self.__updateParams()
        self.__updateResearchPanel()
        self.__updateCrew()
        self.__updateCarouselParams()
        Waiting.hide('updateVehicle')

    def __onIgrTypeChanged(self, *args):
        self.as_setIsIGRS(game_control.g_instance.igr.getRoomType() != IGR_TYPE.NONE, makeHtmlString('html_templates:lobby/header', 'igr_info', {}))

    def __updateState(self):
        isVehicleDisabled = False
        if self.prbDispatcher is not None:
            permission = self.prbDispatcher.getGUIPermissions()
            if permission is not None:
                isVehicleDisabled = not permission.canChangeVehicle()
        msg, msgLvl = g_currentVehicle.getHangarMessage()
        self.as_readyToFightS(g_currentVehicle.isReadyToFight(), msg, msgLvl, g_currentVehicle.isPresent(), isVehicleDisabled, g_currentVehicle.isCrewFull(), g_currentVehicle.isInHangar(), g_currentVehicle.isBroken(), g_currentVehicle.isDisabledInRoaming())
        return

    @process
    def __checkGraphicsSettingsToReset(self):
        isReset = BigWorld.graphicsSettingsWereForcedToReset()
        if isReset and not Hangar.graphicsSettingsResetDialogShown:
            Hangar.graphicsSettingsResetDialogShown = True
            result = yield DialogsInterface.showI18nConfirmDialog('resetGraphics')
            if result:
                self.fireEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_SETTINGS_WINDOW, {'redefinedKeyMode': False}))
        else:
            yield lambda callback=None: callback
        return