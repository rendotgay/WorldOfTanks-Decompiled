# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/framework/entities/abstract/WindowViewMeta.py
# Compiled at: 2013-12-18 07:25:03
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class WindowViewMeta(DAAPIModule):

    def onWindowMinimize(self):
        self._printOverrideError('onWindowMinimize')

    def onSourceLoaded(self):
        self._printOverrideError('onSourceLoaded')

    def as_showWaitingS(self, msg, props):
        return self.flashObject.as_showWaiting(msg, props) if self._isDAAPIInited() else None

    def as_hideWaitingS(self):
        return self.flashObject.as_hideWaiting() if self._isDAAPIInited() else None

    def as_getGeometryS(self):
        return self.flashObject.as_getGeometry() if self._isDAAPIInited() else None

    def as_setGeometryS(self, x, y, width, height):
        return self.flashObject.as_setGeometry(x, y, width, height) if self._isDAAPIInited() else None

    def as_isModalS(self):
        return self.flashObject.as_isModal() if self._isDAAPIInited() else None