# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/TutorialControlMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class TutorialControlMeta(DAAPIModule):

    def restart(self):
        self._printOverrideError('restart')

    def refuse(self):
        self._printOverrideError('refuse')

    def as_setupS(self, config):
        return self.flashObject.as_setup(config) if self._isDAAPIInited() else None

    def as_setPlayerXPLevelS(self, level):
        return self.flashObject.as_setPlayerXPLevel(level) if self._isDAAPIInited() else None

    def as_setChapterInfoS(self, title, description):
        return self.flashObject.as_setChapterInfo(title, description) if self._isDAAPIInited() else None

    def as_clearChapterInfoS(self):
        return self.flashObject.as_clearChapterInfo() if self._isDAAPIInited() else None

    def as_setRunModeS(self):
        return self.flashObject.as_setRunMode() if self._isDAAPIInited() else None

    def as_setRestartModeS(self):
        return self.flashObject.as_setRestartMode() if self._isDAAPIInited() else None

    def as_setDisabledS(self, flag):
        return self.flashObject.as_setDisabled(flag) if self._isDAAPIInited() else None