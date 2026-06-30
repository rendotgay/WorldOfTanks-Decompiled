# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/PrbSendInvitesWindowMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class PrbSendInvitesWindowMeta(DAAPIModule):

    def showError(self, value):
        self._printOverrideError('showError')

    def searchToken(self, value):
        self._printOverrideError('searchToken')

    def setOnlineFlag(self, value):
        self._printOverrideError('setOnlineFlag')

    def sendInvites(self, accountsToInvite, comment):
        self._printOverrideError('sendInvites')

    def as_onReceiveSendInvitesCooldownS(self, value):
        return self.flashObject.as_onReceiveSendInvitesCooldown(value) if self._isDAAPIInited() else None

    def as_setDefaultOnlineFlagS(self, onlineFlag):
        return self.flashObject.as_setDefaultOnlineFlag(onlineFlag) if self._isDAAPIInited() else None

    def as_getFriendsDPS(self):
        return self.flashObject.as_getFriendsDP() if self._isDAAPIInited() else None

    def as_getClanDPS(self):
        return self.flashObject.as_getClanDP() if self._isDAAPIInited() else None

    def as_getSearchDPS(self):
        return self.flashObject.as_getSearchDP() if self._isDAAPIInited() else None

    def as_getReceiverDPS(self):
        return self.flashObject.as_getReceiverDP() if self._isDAAPIInited() else None

    def as_onSearchResultReceivedS(self, result):
        return self.flashObject.as_onSearchResultReceived(result) if self._isDAAPIInited() else None

    def as_setWindowTitleS(self, value):
        return self.flashObject.as_setWindowTitle(value) if self._isDAAPIInited() else None