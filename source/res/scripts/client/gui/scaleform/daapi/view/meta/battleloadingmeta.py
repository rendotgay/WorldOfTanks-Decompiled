# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/BattleLoadingMeta.py
# Compiled at: 2013-07-28 12:08:50
from gui.Scaleform.framework.entities.DAAPIModule import DAAPIModule

class BattleLoadingMeta(DAAPIModule):

    def getData(self):
        self._printOverrideError('getData')

    def as_setMapBGS(self, imgsource):
        return self.flashObject.as_setMapBG(imgsource) if self._isDAAPIInited() else None

    def as_setProgressS(self, val):
        return self.flashObject.as_setProgress(val) if self._isDAAPIInited() else None

    def as_setMapNameS(self, val):
        return self.flashObject.as_setMapName(val) if self._isDAAPIInited() else None

    def as_setBattleTypeNameS(self, name):
        return self.flashObject.as_setBattleTypeName(name) if self._isDAAPIInited() else None

    def as_setBattleTypeFrameNumS(self, frameNum):
        return self.flashObject.as_setBattleTypeFrameNum(frameNum) if self._isDAAPIInited() else None

    def as_setBattleTypeFrameNameS(self, frameName):
        return self.flashObject.as_setBattleTypeFrameName(frameName) if self._isDAAPIInited() else None

    def as_setWinTextS(self, val):
        return self.flashObject.as_setWinText(val) if self._isDAAPIInited() else None

    def as_setTeamsS(self, name1, name2):
        return self.flashObject.as_setTeams(name1, name2) if self._isDAAPIInited() else None

    def as_setTipS(self, val):
        return self.flashObject.as_setTip(val) if self._isDAAPIInited() else None

    def as_setTeamValuesS(self, val):
        return self.flashObject.as_setTeamValues(val) if self._isDAAPIInited() else None