# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/utils/requesters/QuestsProgress.py
# Compiled at: 2013-12-27 04:36:27
import BigWorld
from adisp import async
from gui.shared.utils.requesters.abstract import RequesterAbstract

class QuestsProgress(RequesterAbstract):

    def getQuestProgress(self, qID):
        return self.__getQuestsData().get(qID, {}).get('progress')

    def getTokenCount(self, tokenID):
        tokenData = self.__getTokensData().get(tokenID, {})
        return tokenData.get('count', 0)

    @async
    def _requestCache(self, callback=None):
        BigWorld.player().questProgress.getCache(lambda resID, value: self._response(resID, value, callback))

    def __getQuestsData(self):
        return self.getCacheValue('quests', {})

    def __getTokensData(self):
        return self.getCacheValue('tokens', {})