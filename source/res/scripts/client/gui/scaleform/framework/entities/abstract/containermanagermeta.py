# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/framework/entities/abstract/ContainerManagerMeta.py
# Compiled at: 2014-01-22 05:58:21
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class ContainerManagerMeta(DAAPIModule):

    def isModalViewsIsExists(self):
        self._printOverrideError('isModalViewsIsExists')

    def canCancelPreviousLoading(self, containerType):
        self._printOverrideError('canCancelPreviousLoading')

    def as_getViewS(self, name):
        return self.flashObject.as_getView(name) if self._isDAAPIInited() else None

    def as_showS(self, token, x, y):
        return self.flashObject.as_show(token, x, y) if self._isDAAPIInited() else None

    def as_hideS(self, token):
        return self.flashObject.as_hide(token) if self._isDAAPIInited() else None

    def as_registerContainerS(self, type, token):
        return self.flashObject.as_registerContainer(type, token) if self._isDAAPIInited() else None

    def as_unregisterContainerS(self, type):
        return self.flashObject.as_unregisterContainer(type) if self._isDAAPIInited() else None

    def as_closePopUpsS(self):
        return self.flashObject.as_closePopUps() if self._isDAAPIInited() else None

    def as_isOnTopS(self, cType, vName):
        return self.flashObject.as_isOnTop(cType, vName) if self._isDAAPIInited() else None

    def as_bringToFrontS(self, cType, vName):
        return self.flashObject.as_bringToFront(cType, vName) if self._isDAAPIInited() else None

    def as_getNameByTokenS(self, token):
        return self.flashObject.as_getNameByToken(token) if self._isDAAPIInited() else None

    def as_getViewTypeByTokenS(self, token):
        return self.flashObject.as_getViewTypeByToken(token) if self._isDAAPIInited() else None