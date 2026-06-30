# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/utils/RareAchievementsCache.py
# Compiled at: 2013-12-27 07:30:29
from functools import partial
import Event
from debug_utils import *
from helpers import i18n, getClientLanguage
from account_helpers.rare_achievements import getRareAchievementImage, getRareAchievementImageBig, getRareAchievementText

class IMAGE_TYPE:
    IT_67X71 = 1
    IT_180X180 = 2


class _RaresCache(object):
    DEFAULT_TITLE = i18n.makeString('#tooltips:achievement/action/unavailable/title')
    DEFAULT_DESCR = i18n.makeString('#tooltips:achievement/action/unavailable/descr')

    def __init__(self):
        self.__cache = dict()
        self.onTextReceived = Event.Event()
        self.onImageReceived = Event.Event()

    def request(self, listOfIds):
        LOG_DEBUG('Request action achievements data')
        if not len(listOfIds):
            return
        landId = getClientLanguage()
        for achieveId in listOfIds:
            getRareAchievementText(landId, achieveId, self.__onTextReceived)
            getRareAchievementImage(achieveId, partial(self.__onImageReceived, IMAGE_TYPE.IT_67X71))
            getRareAchievementImageBig(achieveId, partial(self.__onImageReceived, IMAGE_TYPE.IT_180X180))

    def __onTextReceived(self, id, text):
        achieveData = self.__cache.setdefault(id, dict())
        title = text.get('title')
        descr = text.get('description')
        info = text.get('historyInfo')
        cond = text.get('coditions')
        LOG_DEBUG('Text received for achievement: ', text)

        def valueChanged(key, value):
            return value is not None and (key not in achieveData or achieveData[key] != value)

        descrChanged = valueChanged('descr', descr)
        titleChanged = valueChanged('title', title)
        infoChanged = valueChanged('historyInfo', info)
        condChanged = valueChanged('coditions', cond)
        isGenerateEvent = descrChanged or titleChanged or infoChanged or condChanged
        if descr is not None:
            achieveData['descr'] = descr
        if title is not None:
            achieveData['title'] = title
        if info is not None:
            achieveData['historyInfo'] = info
        if cond is not None:
            achieveData['coditions'] = cond
        if isGenerateEvent:
            self.onTextReceived(id, achieveData)
        return

    def __onImageReceived(self, imgType, imgID, imageData):
        achieveData = self.__cache.setdefault(imgID, dict())
        achieveImgData = achieveData.setdefault('image', {})
        LOG_DEBUG('Image received for achievement: %d %d %s' % (imgType, imgID, type(imageData)))
        if imageData is None:
            return
        else:
            isGenerateEvent = imgType not in achieveImgData or achieveImgData[imgType] != imageData
            achieveImgData[imgType] = imageData
            if isGenerateEvent:
                self.onImageReceived(imgType, imgID, imageData)
            else:
                return

    def getTitle(self, achieveID):
        return self.__cache.get(achieveID, dict()).get('title') or _RaresCache.DEFAULT_TITLE

    def getDescription(self, achieveID):
        return self.__cache.get(achieveID, dict()).get('descr') or _RaresCache.DEFAULT_DESCR

    def getImageData(self, imgType, achieveID):
        return self.__cache.get(achieveID, dict()).get('image', {}).get(imgType)

    def getHeroInfo(self, achieveID):
        return self.__cache.get(achieveID, dict()).get('historyInfo')

    def getConditions(self, achieveID):
        return self.__cache.get(achieveID, dict()).get('coditions')


g_rareAchievesCache = _RaresCache()