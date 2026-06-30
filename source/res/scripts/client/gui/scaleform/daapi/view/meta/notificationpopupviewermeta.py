# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/NotificationPopUpViewerMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class NotificationPopUpViewerMeta(DAAPIModule):

    def setListClear(self):
        self._printOverrideError('setListClear')

    def onMessageHided(self, byTimeout, wasNotified):
        self._printOverrideError('onMessageHided')

    def onMessageShowMore(self, data):
        self._printOverrideError('onMessageShowMore')

    def onSecuritySettingsLinkClick(self):
        self._printOverrideError('onSecuritySettingsLinkClick')

    def as_appendMessageS(self, messageData):
        return self.flashObject.as_appendMessage(messageData) if self._isDAAPIInited() else None

    def as_removeAllMessagesS(self):
        return self.flashObject.as_removeAllMessages() if self._isDAAPIInited() else None

    def as_layoutInfoS(self, data):
        return self.flashObject.as_layoutInfo(data) if self._isDAAPIInited() else None

    def as_initInfoS(self, maxMessagessCount, messagelivingTime, padding, animationSpeed):
        return self.flashObject.as_initInfo(maxMessagessCount, messagelivingTime, padding, animationSpeed) if self._isDAAPIInited() else None