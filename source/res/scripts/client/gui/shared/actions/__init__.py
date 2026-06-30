# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/actions/__init__.py
# Compiled at: 2014-01-22 05:58:21
import BigWorld
from ConnectionManager import connectionManager
from adisp import process
from debug_utils import LOG_DEBUG, LOG_ERROR
from gui.LobbyContext import g_lobbyContext
from gui.Scaleform.Waiting import Waiting
from gui.Scaleform.framework import AppRef, ViewTypes
from gui.prb_control.context import LeavePrbCtx, LeaveUnitCtx
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
from gui.shared.events import LoginEventEx
from gui.shared.actions.chains import ActionsChain
from predefined_hosts import g_preDefinedHosts
__all__ = ['LeavePrbModalEntity',
 'DisconnectFromPeriphery',
 'ConnectToPeriphery',
 'PrbInvitesInit',
 'ActionsChain']

class Action(object):

    def __init__(self):
        super(Action, self).__init__()
        self._completed = False
        self._running = False

    def invoke(self):
        pass

    def isInstantaneous(self):
        return True

    def isRunning(self):
        return self._running

    def isCompleted(self):
        return self._completed


CONNECT_TO_PERIPHERY_DELAY = 2.0

class LeavePrbModalEntity(Action):

    def __init__(self):
        super(LeavePrbModalEntity, self).__init__()
        self._running = False

    def invoke(self):
        from gui.prb_control.dispatcher import g_prbLoader
        dispatcher = g_prbLoader.getDispatcher()
        if dispatcher:
            if dispatcher.getPrbFunctional().hasEntity():
                self._running = True
                self.__doLeave(dispatcher, LeavePrbCtx(waitingID='prebattle/leave'))
            elif dispatcher.getUnitFunctional().hasEntity():
                self._running = True
                self.__doLeave(dispatcher, LeaveUnitCtx(waitingID='prebattle/leave'))
            else:
                LOG_DEBUG('Leave prebattle. Player has not prebattle')
                self._completed = True

    def isInstantaneous(self):
        return False

    @process
    def __doLeave(self, dispatcher, ctx):
        self._completed = yield dispatcher.leave(ctx)
        if self._completed:
            LOG_DEBUG('Leave modal entity. Player left prebattle/unit.')
        else:
            LOG_ERROR('Leave modal entity. Action was failed.')
        self._running = False


class DisconnectFromPeriphery(Action, AppRef):

    def __init__(self):
        super(DisconnectFromPeriphery, self).__init__()

    def isInstantaneous(self):
        return False

    def invoke(self):
        self._running = True
        self.app.logoff()

    def isRunning(self):
        from gui.Scaleform.daapi.settings import VIEW_ALIAS
        view = self.app.containerManager.getView(ViewTypes.DEFAULT)
        if view and view.settings.alias == VIEW_ALIAS.LOGIN and view._isCreated() and connectionManager.isDisconnected():
            LOG_DEBUG('Disconnect action. Player came to login')
            self._completed = True
            self._running = False
        return self._running


class ConnectToPeriphery(Action, AppRef):

    def __init__(self, peripheryID):
        super(ConnectToPeriphery, self).__init__()
        self.__host = g_preDefinedHosts.periphery(peripheryID)
        self.__endTime = None
        self.__credentials = g_lobbyContext.getCredentials()
        return

    def isInstantaneous(self):
        return False

    def isRunning(self):
        if self.__endTime and self.__endTime <= BigWorld.time():
            self.__endTime = None
            self.__doConnect()
        return super(ConnectToPeriphery, self).isRunning()

    def invoke(self):
        if self.__host and self.__credentials:
            if len(self.__credentials) < 2:
                self._completed = False
                LOG_ERROR('Connect action. Login info is invalid')
                return
            login, token2 = self.__credentials
            if not login or not token2:
                self._completed = False
                LOG_ERROR('Connect action. Login info is invalid')
                return
            self._running = True
            self.__endTime = BigWorld.time() + CONNECT_TO_PERIPHERY_DELAY
            Waiting.show('login')
        else:
            LOG_ERROR('Connect action. Login info is invalid')
            self._completed = False
            self._running = False

    def __doConnect(self):
        login, token2 = self.__credentials
        self.__addHandlers()
        connectionManager.connect(self.__host.url, login, '', self.__host.keyPath, token2=token2)

    def __addHandlers(self):
        g_eventBus.addListener(LoginEventEx.ON_LOGIN_QUEUE_CLOSED, self.__onLoginQueueClosed, scope=EVENT_BUS_SCOPE.LOBBY)
        connectionManager.connectionStatusCallbacks += self.__onConnectionStatus

    def __removeHandlers(self):
        g_eventBus.removeListener(LoginEventEx.ON_LOGIN_QUEUE_CLOSED, self.__onLoginQueueClosed, scope=EVENT_BUS_SCOPE.LOBBY)
        connectionManager.connectionStatusCallbacks -= self.__onConnectionStatus

    def __onConnectionStatus(self, stage, status, serverMsg, isAutoRegister):
        self.__removeHandlers()
        if stage == 1 and status == 'LOGGED_ON':
            self._completed = True
            LOG_DEBUG('Connect action. Player login to periphery')
        else:
            LOG_DEBUG('Connect action. Player can not login to periphery')
            self._completed = False
        self._running = False

    def __onLoginQueueClosed(self, _):
        self.__removeHandlers()
        self._completed = False
        self._running = False
        LOG_DEBUG('Connect action. Player exit from login queue')


class PrbInvitesInit(Action):

    def __init__(self):
        super(PrbInvitesInit, self).__init__()

    def isInstantaneous(self):
        return False

    def invoke(self):
        from gui.prb_control.dispatcher import g_prbLoader
        invitesManager = g_prbLoader.getInvitesManager()
        if invitesManager:
            if invitesManager.isInited():
                LOG_DEBUG('Invites init action. Invites init action. List of invites is build')
                self._completed = True
            else:
                self._running = True
                invitesManager.onReceivedInviteListInited += self.__onInvitesListInited
        else:
            LOG_ERROR('Invites init action. Invites manager not found')
            self._completed = False

    def __onInvitesListInited(self):
        from gui.prb_control.dispatcher import g_prbLoader
        invitesManager = g_prbLoader.getInvitesManager()
        if invitesManager:
            LOG_DEBUG('Invites init action. List of invites is build')
            invitesManager.onReceivedInviteListInited -= self.__onInvitesListInited
        else:
            LOG_ERROR('Invites manager not found')
        self._completed = True
        self._running = False


class WaitFlagActivation(Action):

    def __init__(self):
        super(WaitFlagActivation, self).__init__()
        self._isActive = False

    def activate(self):
        LOG_DEBUG('Flag is activated')
        self._isActive = True

    def inactivate(self):
        LOG_DEBUG('Flag is inactivated')
        self._isActive = False

    def invoke(self):
        if not self._isActive:
            self._running = True
        else:
            self._completed = True

    def isRunning(self):
        if self._isActive:
            self._running = False
            self._completed = True
        return self._running

    def isInstantaneous(self):
        return False