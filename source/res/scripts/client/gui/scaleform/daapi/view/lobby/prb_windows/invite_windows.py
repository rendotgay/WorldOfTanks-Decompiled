# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/prb_windows/invite_windows.py
# Compiled at: 2013-12-18 09:16:28
from PlayerEvents import g_playerEvents
from adisp import process
from gui.Scaleform.framework.entities.abstract.AbstractWindowView import AbstractWindowView
from gui.prb_control import getPrebattleAutoInvites
from gui.prb_control.context import JoinBattleSessionCtx
from messenger.ext import channel_num_gen
from messenger.gui import events_dispatcher
from messenger.m_constants import LAZY_CHANNEL
from predefined_hosts import g_preDefinedHosts
from gui import DialogsInterface
from gui.shared import actions
from gui.Scaleform.daapi.view.meta.ReceivedInviteWindowMeta import ReceivedInviteWindowMeta
from gui.Scaleform.framework.entities.View import View
from gui.prb_control.formatters.invites import PrbReceivedInviteInfo, PrbAutoInviteInfo
from gui.prb_control.prb_helpers import prbInvitesProperty, GlobalListener, prbPeripheriesHandlerProperty, prbAutoInvitesProperty
__author__ = 'd_savitski'

class _DisableNotify(actions.Action):

    def __init__(self, clientID):
        super(_DisableNotify, self).__init__()
        self.__clientID = clientID

    def invoke(self):
        events_dispatcher.notifyCarousel(self.__clientID, notify=False)
        self._completed = True


class _InviteWindow(View, AbstractWindowView, GlobalListener, ReceivedInviteWindowMeta):

    def __init__(self, inviteInfo):
        super(_InviteWindow, self).__init__()
        self._inviteInfo = inviteInfo

    def onPrbFunctionalInited(self):
        self._updateReceivedInfo()

    def onPrbFunctionalFinished(self):
        self._updateReceivedInfo()

    def onTeamStatesReceived(self, functional, team1State, team2State):
        self._updateReceivedInfo()

    def onIntroUnitFunctionalInited(self):
        self._updateReceivedInfo()

    def onIntroUnitFunctionalFinished(self):
        self._updateReceivedInfo()

    def onUnitFunctionalInited(self):
        self._updateReceivedInfo()

    def onUnitFunctionalFinished(self):
        self._updateReceivedInfo()

    def onUnitStateChanged(self, state, timeLeft):
        self._updateReceivedInfo()

    def cancelInvite(self):
        self.onWindowClose()

    def onWindowClose(self):
        self.destroy()

    def _populate(self):
        super(_InviteWindow, self)._populate()
        self.startGlobalListening()
        self.as_setTitleS(self._inviteInfo.getTitle())
        self._updateReceivedInfo()

    def _dispose(self):
        self._inviteInfo = None
        self.stopGlobalListening()
        super(_InviteWindow, self)._dispose()
        return

    def _updateReceivedInfo(self):
        self.as_setReceivedInviteInfoS(self._inviteInfo.as_dict())


class ReceivedInviteWindow(_InviteWindow):

    def __init__(self, ctx):
        super(ReceivedInviteWindow, self).__init__(PrbReceivedInviteInfo(ctx.get('inviteID')))

    @prbInvitesProperty
    def prbInvites(self):
        pass

    @process
    def acceptInvite(self):
        yield lambda callback: callback(None)
        postActions = []
        if self.prbDispatcher.hasModalEntity():
            postActions.append(actions.LeavePrbModalEntity())
        inviteID = self._inviteInfo.getID()
        invite, _ = self.prbInvites.getReceivedInvite(inviteID)
        if invite.anotherPeriphery:
            success = True
            if g_preDefinedHosts.isRoamingPeriphery(invite.peripheryID):
                success = yield DialogsInterface.showI18nConfirmDialog('changeRoamingPeriphery')
            if not success:
                return
            postActions.append(actions.DisconnectFromPeriphery())
            postActions.append(actions.ConnectToPeriphery(invite.peripheryID))
            postActions.append(actions.PrbInvitesInit())
        self.prbInvites.acceptInvite(inviteID, postActions=postActions)
        self.onWindowClose()

    def declineInvite(self):
        self.prbInvites.declineInvite(self._inviteInfo.getID())
        self.onWindowClose()

    def _populate(self):
        super(ReceivedInviteWindow, self)._populate()
        self.prbInvites.onReceivedInviteListModified += self.__invitesListModified

    def _dispose(self):
        self.prbInvites.onReceivedInviteListModified -= self.__invitesListModified
        super(ReceivedInviteWindow, self)._dispose()

    def __invitesListModified(self, _, changed, deleted):
        inviteID = self._inviteInfo.getID()
        if len(deleted) > 0 and inviteID in deleted:
            self.onWindowClose()
            return
        if len(changed) > 0 and inviteID in changed:
            self._updateReceivedInfo()


class AutoInviteWindow(_InviteWindow):

    def __init__(self, ctx):
        super(AutoInviteWindow, self).__init__(PrbAutoInviteInfo(ctx.get('prbID')))

    @prbPeripheriesHandlerProperty
    def prbPeripheriesHandler(self):
        return None

    @prbAutoInvitesProperty
    def prbAutoInvites(self):
        return None

    @process
    def acceptInvite(self):
        yield lambda callback: callback(None)
        prbID = self._inviteInfo.getID()
        invite = self.prbAutoInvites.getInvite(prbID)
        postActions = []
        if self.prbDispatcher.hasModalEntity():
            postActions.append(actions.LeavePrbModalEntity())
        finishActions = [_DisableNotify(channel_num_gen.getClientID4LazyChannel(LAZY_CHANNEL.SPECIAL_BATTLES))]
        if g_preDefinedHosts.isRoamingPeriphery(invite.peripheryID):
            success = yield DialogsInterface.showI18nConfirmDialog('changeRoamingPeriphery')
            if not success:
                return
        self.prbPeripheriesHandler.join(invite.peripheryID, JoinBattleSessionCtx(prbID, invite.prbType, 'prebattle/join'), postActions, finishActions)

    def declineInvite(self):
        self.onWindowClose()

    def _populate(self):
        super(AutoInviteWindow, self)._populate()
        g_playerEvents.onPrebattleAutoInvitesChanged += self.__onPrbAutoInvitesChanged

    def _dispose(self):
        g_playerEvents.onPrebattleAutoInvitesChanged -= self.__onPrbAutoInvitesChanged
        super(AutoInviteWindow, self)._dispose()

    def __onPrbAutoInvitesChanged(self):
        if self._inviteInfo.getID() not in getPrebattleAutoInvites():
            self.destroy()