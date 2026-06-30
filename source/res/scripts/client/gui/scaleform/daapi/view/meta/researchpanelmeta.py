# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/ResearchPanelMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class ResearchPanelMeta(DAAPIModule):

    def goToResearch(self):
        self._printOverrideError('goToResearch')

    def as_setEarnedXPS(self, earnedXP):
        return self.flashObject.as_setEarnedXP(earnedXP) if self._isDAAPIInited() else None

    def as_setEliteS(self, isElite):
        return self.flashObject.as_setElite(isElite) if self._isDAAPIInited() else None