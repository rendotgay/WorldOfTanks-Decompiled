# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/NotificationInvitesWindowMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class NotificationInvitesWindowMeta(DAAPIModule):

    def requestInvites(self):
        self._printOverrideError('requestInvites')

    def selectedInvite(self, value):
        self._printOverrideError('selectedInvite')

    def as_setInvitesS(self, value):
        return self.flashObject.as_setInvites(value) if self._isDAAPIInited() else None