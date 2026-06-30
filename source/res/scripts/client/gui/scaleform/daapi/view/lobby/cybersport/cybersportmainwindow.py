# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/CyberSportMainWindow.py
# Compiled at: 2014-01-11 09:43:01
from UnitBase import UNIT_BROWSER_ERROR
from account_helpers.AccountSettings import AccountSettings
from adisp import process
from debug_utils import LOG_ERROR
from gui import DialogsInterface, SystemMessages
from gui.LobbyContext import g_lobbyContext
from gui.Scaleform.daapi.view.dialogs import I18nConfirmDialogMeta
from gui.Scaleform.daapi.view.lobby.cyberSport import NavigationStack
from gui.Scaleform.daapi.view.lobby.cyberSport.CyberSportIntroView import CyberSportIntroView
from gui.Scaleform.daapi.view.meta.CyberSportMainWindowMeta import CyberSportMainWindowMeta
from gui.Scaleform.framework.entities.View import View
from gui.Scaleform.framework.entities.abstract.AbstractWindowView import AbstractWindowView
from gui.Scaleform.genConsts.CYBER_SPORT_ALIASES import CYBER_SPORT_ALIASES
from gui.Scaleform.locale.CYBERSPORT import CYBERSPORT
from gui.prb_control import context, events_dispatcher
from gui.prb_control.formatters import messages
from gui.prb_control.prb_helpers import GlobalListener, prbPeripheriesHandlerProperty
from gui.prb_control import settings
from gui.shared import EVENT_BUS_SCOPE, events
from helpers import i18n
from messenger import MessengerEntry
from messenger.gui.Scaleform.sf_settings import MESSENGER_VIEW_ALIAS
from messenger.proto.bw import find_criteria
from gui.Scaleform.managers.windows_stored_data import DATA_TYPE, TARGET_ID
from gui.Scaleform.managers.windows_stored_data import stored_window

@stored_window(DATA_TYPE.UNIQUE_WINDOW, TARGET_ID.CHANNEL_CAROUSEL)
class CyberSportMainWindow(View, AbstractWindowView, CyberSportMainWindowMeta, GlobalListener):

    def __init__(self):
        super(CyberSportMainWindow, self).__init__()
        self._viewToLoad = None
        self._viewToUnload = None
        self._currentView = None
        self.currentState = ''
        self.__writeSettings()
        return

    def __writeSettings(self):
        settings = dict(AccountSettings.getSettings('unitWindow'))
        settings['isOpened'] = True
        AccountSettings.setSettings('unitWindow', settings)

    @property
    def chat(self):
        chat = None
        if MESSENGER_VIEW_ALIAS.CHANNEL_COMPONENT in self.components:
            chat = self.components[MESSENGER_VIEW_ALIAS.CHANNEL_COMPONENT]
        return chat

    @prbPeripheriesHandlerProperty
    def prbPeripheriesHandler(self):
        return None

    def onUnitFunctionalInited(self):
        self._requestViewLoad(CYBER_SPORT_ALIASES.UNIT_VIEW_UI, self.unitFunctional.getID())

    def onUnitFunctionalFinished(self):
        CyberSportIntroView._selectedVehicles = None
        if self.unitFunctional.getExit() == settings.FUNCTIONAL_EXIT.INTRO_UNIT:
            if not self.__isBackClicked or self.unitFunctional.isKicked():
                self.__goToNextUnitView(closeForced=True)
        else:
            NavigationStack.clear()
        return

    def onUnitStateChanged(self, state, timeLeft):
        if state.isInIdle():
            if state.isInSearch():
                self.as_enableWndCloseBtnS(False)
                self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_WAITING_PLAYERS_STATE
            elif state.isInQueue():
                self.as_enableWndCloseBtnS(False)
                self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_ENEMY_STATE
            else:
                LOG_ERROR('View for modal state is not resolved', state)
            self.__initState(timeLeft=timeLeft)
        else:
            self.__clearState()

    def onUnitPlayerStateChanged(self, pInfo):
        if self.unitFunctional.getState().isInIdle():
            self.__initState()

    def onUnitErrorReceived(self, errorCode):
        self.as_autoSearchEnableBtnS(True)

    def onUnitPlayerOnlineStatusChanged(self, pInfo):
        if pInfo.isOffline():
            key = settings.UNIT_NOTIFICATION_KEY.PLAYER_OFFLINE
        else:
            key = settings.UNIT_NOTIFICATION_KEY.PLAYER_ONLINE
        self.__addPlayerNotification(key, pInfo)

    def onUnitPlayerAdded(self, pInfo):
        if not pInfo.isInvite():
            self.__addPlayerNotification(settings.UNIT_NOTIFICATION_KEY.PLAYER_ADDED, pInfo)

    def onUnitPlayerRemoved(self, pInfo):
        if not pInfo.isInvite():
            self.__addPlayerNotification(settings.UNIT_NOTIFICATION_KEY.PLAYER_REMOVED, pInfo)

    def onIntroUnitFunctionalFinished(self):
        if self.unitFunctional.getExit() != settings.FUNCTIONAL_EXIT.UNIT:
            NavigationStack.clear()

    def onUnitAutoSearchStarted(self, timeLeft):
        self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_COMMANDS_STATE
        self.as_enableWndCloseBtnS(False)
        self.__initState(timeLeft=timeLeft)

    def onUnitAutoSearchFinished(self):
        self.__clearState()

    def onUnitAutoSearchSuccess(self, acceptDelta):
        self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_CONFIRMATION_STATE
        self.__initState(acceptDelta=acceptDelta)

    def onUnitBrowserErrorReceived(self, errorCode):
        if errorCode == UNIT_BROWSER_ERROR.ACCEPT_TIMEOUT:
            self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_ERROR_STATE
            self.__initState()
        else:
            self.as_autoSearchEnableBtnS(True)

    def onWindowClose(self):
        self.prbDispatcher.doLeaveAction(context.LeaveUnitCtx(waitingID='prebattle/leave', funcExit=settings.FUNCTIONAL_EXIT.NO_FUNC))

    def onWindowMinimize(self):
        self.destroy()
        events_dispatcher.showUnitProgressInCarousel()

    def isBackBtnVisible(self):
        return self._currentView != CYBER_SPORT_ALIASES.INTRO_VIEW_UI

    def onAutoMatch(self, value, vehTypes):
        if value == CYBER_SPORT_ALIASES.INTRO_VIEW_UI:
            self.unitFunctional.request(context.AutoSearchUnitCtx(vehTypes=vehTypes))

    def onBrowseUnits(self):
        self._requestViewLoad(CYBER_SPORT_ALIASES.UNITS_LIST_VIEW_UI, None)
        return

    def onCreateUnit(self):
        self.__requestToCreate()

    def onJoinUnit(self, unitMgrID, peripheryID, slotIndex):
        ctx = context.JoinUnitCtx(unitMgrID, slotIndex, waitingID='prebattle/join')
        if g_lobbyContext.isAnotherPeriphery(peripheryID):
            if g_lobbyContext.isPeripheryAvailable(peripheryID):
                self.__requestToReloginAndJoin(peripheryID, ctx)
            else:
                SystemMessages.pushI18nMessage('#system_messages:periphery/errors/isNotAvailable', type=SystemMessages.SM_TYPE.Error)
        else:
            self.__requestToJoin(ctx)

    def onBackClick(self):
        self.__isBackClicked = True
        self.__goToNextUnitView()

    def autoSearchApply(self, value):
        if value == CYBER_SPORT_ALIASES.AUTO_SEARCH_CONFIRMATION_STATE:
            self.unitFunctional.request(context.AcceptSearchUnitCtx())
        elif value == CYBER_SPORT_ALIASES.AUTO_SEARCH_ERROR_STATE:
            self.currentState = CYBER_SPORT_ALIASES.AUTO_SEARCH_COMMANDS_STATE
            self.unitFunctional.request(context.AutoSearchUnitCtx())

    def autoSearchCancel(self, value):
        self.currentState = value
        if value == CYBER_SPORT_ALIASES.AUTO_SEARCH_COMMANDS_STATE or value == CYBER_SPORT_ALIASES.AUTO_SEARCH_ERROR_STATE or value == CYBER_SPORT_ALIASES.AUTO_SEARCH_WAITING_PLAYERS_STATE:
            self.unitFunctional.request(context.AutoSearchUnitCtx(action=0))
        elif value == CYBER_SPORT_ALIASES.AUTO_SEARCH_CONFIRMATION_STATE:
            self.unitFunctional.request(context.DeclineSearchUnitCtx())
        elif value == CYBER_SPORT_ALIASES.AUTO_SEARCH_ENEMY_STATE:
            self.unitFunctional.request(context.BattleQueueUnitCtx(action=0))

    def _onRegisterFlashComponent(self, viewPy, alias):
        super(CyberSportMainWindow, self)._onRegisterFlashComponent(viewPy, alias)
        if alias == MESSENGER_VIEW_ALIAS.CHANNEL_COMPONENT:
            channels = MessengerEntry.g_instance.gui.channelsCtrl
            controller = None
            if channels:
                controller = channels.getControllerByCriteria(find_criteria.BWPrbChannelFindCriteria(self.unitFunctional.getPrbType()))
            if controller is not None:
                controller.setView(viewPy)
            else:
                self.addListener(events.MessengerEvent.PRB_CHANNEL_CTRL_INITED, self.__handleUnitChannelControllerInited, scope=EVENT_BUS_SCOPE.LOBBY)
            return
        else:
            if self._viewToLoad is not None:
                NavigationStack.nav2Next(*self._viewToLoad)
                flashAlias, pyAlias, itemID = self._viewToLoad
                if pyAlias == alias:
                    viewPy.setData(itemID)
                    self._viewToLoad = None
            return

    def _onUnregisterFlashComponent(self, viewPy, alias):
        super(CyberSportMainWindow, self)._onUnregisterFlashComponent(viewPy, alias)
        if alias == MESSENGER_VIEW_ALIAS.CHANNEL_COMPONENT:
            chat = self.chat
            if chat:
                chat.removeController()

    def _requestViewLoad(self, flashAlias, itemID, closeForced=False):
        if flashAlias in CYBER_SPORT_ALIASES.FLASH_ALIASES:
            pyAlias = CYBER_SPORT_ALIASES.PYTHON_ALIASES[CYBER_SPORT_ALIASES.FLASH_ALIASES.index(flashAlias)]
            self._viewToLoad = (flashAlias, pyAlias, itemID)
            self._processStacks(closeForced=closeForced)
        else:
            LOG_ERROR('Passed flash alias is not registered:', flashAlias)

    def _closeCallback(self, canBeClosed):
        self._viewToUnload = None
        if canBeClosed:
            NavigationStack.nav2Prev()
            self._processStacks()
        return

    def _processStacks(self, closeForced=False):
        if self._viewToUnload is not None:
            flashAlias, pyAlias, itemID = self._viewToUnload
            pyView = self.components.get(pyAlias)
            if pyView is not None:
                if not closeForced:
                    pyView.canBeClosed(lambda canBeClosed: self._closeCallback(canBeClosed))
                else:
                    self._closeCallback(True)
        elif self._viewToLoad is not None:
            flashAlias, pyAlias, itemID = self._viewToLoad
            self._currentView = flashAlias
            self.as_loadViewS(flashAlias, pyAlias)
            self.__isBackClicked = False
        return

    def _populate(self):
        super(CyberSportMainWindow, self)._populate()
        self.startGlobalListening()
        self.addListener(events.HideWindowEvent.HIDE_UNIT_WINDOW, self.__handleUnitWindowHide, scope=EVENT_BUS_SCOPE.LOBBY)
        unitMgrID = self.unitFunctional.getID()
        if unitMgrID > 0:
            self._requestViewLoad(CYBER_SPORT_ALIASES.UNIT_VIEW_UI, unitMgrID)
        else:
            self.__initIntroUnitView()
        self.unitFunctional.initEvents(self)
        events_dispatcher.hideUnitProgressInCarousel()

    def _dispose(self):
        chat = self.chat
        if chat:
            chat.minimize()
        self._itemIdMap = None
        self._viewToLoad = None
        self._viewToUnload = None
        self._currentView = None
        super(CyberSportMainWindow, self)._dispose()
        self.stopGlobalListening()
        self.removeListener(events.HideWindowEvent.HIDE_UNIT_WINDOW, self.__handleUnitWindowHide, scope=EVENT_BUS_SCOPE.LOBBY)
        self.removeListener(events.MessengerEvent.PRB_CHANNEL_CTRL_INITED, self.__handleUnitChannelControllerInited, scope=EVENT_BUS_SCOPE.LOBBY)
        return

    @process
    def __requestToCreate(self):
        yield self.prbDispatcher.create(context.CreateUnitCtx(waitingID='prebattle/create'))

    @process
    def __requestToJoin(self, ctx):
        yield self.prbDispatcher.join(ctx)

    @process
    def __requestToReloginAndJoin(self, peripheryID, ctx):
        result = yield DialogsInterface.showDialog(I18nConfirmDialogMeta('cyberSport/changePeriphery', messageCtx={'host': g_lobbyContext.getPeripheryName(peripheryID)}))
        if result:
            self.prbPeripheriesHandler.join(peripheryID, ctx)

    def __handleUnitWindowHide(self, _):
        self.destroy()

    def __initIntroUnitView(self):
        NavigationStack.exclude(CYBER_SPORT_ALIASES.UNIT_VIEW_UI)
        if NavigationStack.hasHistory():
            flashAlias, _, itemID = NavigationStack.current()
            self._requestViewLoad(flashAlias, itemID)
        else:
            self._requestViewLoad(CYBER_SPORT_ALIASES.INTRO_VIEW_UI, None)
        return

    def __goToNextUnitView(self, closeForced=False):
        if NavigationStack.hasHistory():
            self._viewToUnload = NavigationStack.current()
            self._viewToLoad = NavigationStack.prev()
            if self._viewToLoad is None:
                self._requestViewLoad(CYBER_SPORT_ALIASES.INTRO_VIEW_UI, None, closeForced=closeForced)
            else:
                self._processStacks(closeForced=closeForced)
        else:
            self._requestViewLoad(CYBER_SPORT_ALIASES.INTRO_VIEW_UI, None, closeForced=closeForced)
        return

    def __initState(self, timeLeft=0, acceptDelta=0):
        model = None
        if self.currentState == CYBER_SPORT_ALIASES.AUTO_SEARCH_COMMANDS_STATE:
            message = i18n.makeString(CYBERSPORT.WINDOW_AUTOSEARCH_SEARCHCOMMAND_CXTDNMMESSAGE, settings.AUTO_SEARCH_UNITS_ARG_TIME)
            model = self.__createAutoUpdateModel(self.currentState, timeLeft, message, [])
        elif self.currentState == CYBER_SPORT_ALIASES.AUTO_SEARCH_CONFIRMATION_STATE:
            model = self.__createAutoUpdateModel(self.currentState, acceptDelta, '', [])
        elif self.currentState == CYBER_SPORT_ALIASES.AUTO_SEARCH_WAITING_PLAYERS_STATE:
            model = self.__createAutoUpdateModel(self.currentState, timeLeft, '', self.unitFunctional.getReadyStates())
        elif self.currentState == CYBER_SPORT_ALIASES.AUTO_SEARCH_ENEMY_STATE:
            model = self.__createAutoUpdateModel(self.currentState, timeLeft, '', [])
        elif self.currentState == CYBER_SPORT_ALIASES.AUTO_SEARCH_ERROR_STATE:
            model = self.__createAutoUpdateModel(self.currentState, 0, '', [])
        if model is not None:
            self.as_changeAutoSearchStateS(model)
        return

    def __clearState(self):
        self.currentState = ''
        self.as_enableWndCloseBtnS(True)
        self.as_hideAutoSearchS()

    def __createAutoUpdateModel(self, state, countDownSeconds, ctxMessage, playersReadiness):
        permissions = self.unitFunctional.getPermissions(unitIdx=self.unitFunctional.getUnitIdx())
        model = {'state': state,
         'countDownSeconds': countDownSeconds,
         'contextMessage': ctxMessage,
         'playersReadiness': playersReadiness,
         'canInvokeAutoSearch': permissions.canInvokeAutoSearch(),
         'canInvokeBattleQueue': permissions.canStopBattleQueue()}
        return model

    def __addPlayerNotification(self, key, pInfo):
        chat = self.chat
        if chat and not pInfo.isCurrentPlayer():
            chat.as_addMessageS(messages.getUnitPlayerNotification(key, pInfo))

    def __handleUnitChannelControllerInited(self, event):
        ctx = event.ctx
        prbType = ctx.get('prbType', 0)
        if prbType is 0:
            LOG_ERROR('Prebattle type is not defined', ctx)
            return
        else:
            controller = ctx.get('controller')
            if controller is None:
                LOG_ERROR('Channel controller is not defined', ctx)
                return
            if prbType is self.unitFunctional.getPrbType():
                chat = self.chat
                if chat is not None:
                    controller.setView(chat)
            return