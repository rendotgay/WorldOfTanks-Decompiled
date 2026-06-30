# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/NotificationsListMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class NotificationsListMeta(DAAPIModule):

    def onWindowClose(self):
        self._printOverrideError('onWindowClose')

    def onMessageShowMore(self, data):
        self._printOverrideError('onMessageShowMore')

    def onSecuritySettingsLinkClick(self):
        self._printOverrideError('onSecuritySettingsLinkClick')

    def as_setInitDataS(self, value):
        return self.flashObject.as_setInitData(value) if self._isDAAPIInited() else None

    def as_setMessagesListS(self, value):
        return self.flashObject.as_setMessagesList(value) if self._isDAAPIInited() else None

    def as_appendMessageS(self, messageData):
        return self.flashObject.as_appendMessage(messageData) if self._isDAAPIInited() else None

    def as_layoutInfoS(self, data):
        return self.flashObject.as_layoutInfo(data) if self._isDAAPIInited() else None