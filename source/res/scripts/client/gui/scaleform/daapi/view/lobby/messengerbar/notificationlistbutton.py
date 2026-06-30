# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/messengerBar/NotificationListButton.py
# Compiled at: 2013-10-18 09:57:35
from gui.Scaleform.daapi.view.meta.NotificationListButtonMeta import NotificationListButtonMeta
from notification import NotificationMVC

class NotificationListButton(NotificationListButtonMeta):

    def __init__(self):
        super(NotificationListButton, self).__init__()
        self._model = NotificationMVC.g_instance.getModel()
        self._model.onNotifiedMessagesCountChanged += self.__notifiedMessagesCountChangeHandler
        self._model.onPopupPreventedMessagesChanged += self.__onPopupPreventedMessagesChanged

    def _populate(self):
        super(NotificationListButton, self)._populate()
        self.__updateBlinking(False)

    def __updateBlinking(self, checkNotified=True):
        hasPreventedMessages = self._model.getHasPopupPreventedMessages()
        hasNotifiedMessages = self._model.getNotifiedMessagesCount() > 0
        blinking = hasPreventedMessages or (hasNotifiedMessages if checkNotified else False)
        self.as_setStateS(blinking)

    def __onPopupPreventedMessagesChanged(self):
        self.__updateBlinking()

    def __notifiedMessagesCountChangeHandler(self, notifyMessagesCount):
        self.__updateBlinking()

    def handleClick(self):
        self._model.setListDisplayState()
        self._model.setHasPopupPreventedMessages(False)

    def _dispose(self):
        if self._model:
            self._model.onNotifiedMessagesCountChanged -= self.__notifiedMessagesCountChangeHandler
            self._model.onPopupPreventedMessagesChanged -= self.__onPopupPreventedMessagesChanged
            self._model = None
        super(NotificationListButton, self)._dispose()
        return