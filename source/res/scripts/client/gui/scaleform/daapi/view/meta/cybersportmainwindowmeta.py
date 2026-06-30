# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/CyberSportMainWindowMeta.py
# Compiled at: 2013-10-26 08:32:40
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class CyberSportMainWindowMeta(DAAPIModule):

    def isBackBtnVisible(self):
        self._printOverrideError('isBackBtnVisible')

    def onAutoMatch(self, value, values):
        self._printOverrideError('onAutoMatch')

    def autoSearchApply(self, value):
        self._printOverrideError('autoSearchApply')

    def autoSearchCancel(self, value):
        self._printOverrideError('autoSearchCancel')

    def onBrowseUnits(self):
        self._printOverrideError('onBrowseUnits')

    def onCreateUnit(self):
        self._printOverrideError('onCreateUnit')

    def onJoinUnit(self, unitId, peripheryID, slotIndex):
        self._printOverrideError('onJoinUnit')

    def onBackClick(self):
        self._printOverrideError('onBackClick')

    def as_autoSearchEnableBtnS(self, value):
        return self.flashObject.as_autoSearchEnableBtn(value) if self._isDAAPIInited() else None

    def as_loadViewS(self, flashAlias, pyAlias):
        return self.flashObject.as_loadView(flashAlias, pyAlias) if self._isDAAPIInited() else None

    def as_changeAutoSearchStateS(self, value):
        return self.flashObject.as_changeAutoSearchState(value) if self._isDAAPIInited() else None

    def as_hideAutoSearchS(self):
        return self.flashObject.as_hideAutoSearch() if self._isDAAPIInited() else None

    def as_enableWndCloseBtnS(self, value):
        return self.flashObject.as_enableWndCloseBtn(value) if self._isDAAPIInited() else None