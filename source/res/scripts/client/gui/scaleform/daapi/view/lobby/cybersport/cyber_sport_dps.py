# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/cyber_sport_dps.py
# Compiled at: 2014-01-11 08:48:26
import BigWorld
from debug_utils import LOG_ERROR
from gui.LobbyContext import g_lobbyContext
from gui.Scaleform.daapi.view.lobby.cyberSport.vo_conterters import makePlayerVO, makeUnitShortVO
from gui.Scaleform.framework import AppRef
from gui.Scaleform.framework.entities.DAAPIDataProvider import DAAPIDataProvider
from gui.prb_control.info import getUnitCandidatesComparator
from gui.prb_control.prb_helpers import unitFunctionalProperty
from messenger import g_settings
from messenger.storage import storage_getter

class CandidatesDataProvider(DAAPIDataProvider, AppRef):

    def __init__(self):
        super(CandidatesDataProvider, self).__init__()
        self.clear()

    def init(self, flashObject, candidates):
        self.setFlashObject(flashObject)
        self.rebuild(candidates)

    def fini(self):
        self.clear()
        self._dispose()

    def clear(self):
        self.__list = []
        self.__mapping = {}

    @property
    def collection(self):
        return self.__list

    def buildList(self, candidates):
        self.clear()
        if self.app is not None:
            isPlayerSpeaking = self.app.voiceChatManager.isPlayerSpeaking
        else:
            isPlayerSpeaking = lambda dbID: False
        userGetter = storage_getter('users')().getUser
        colorGetter = g_settings.getColorScheme('rosters').getColors
        mapping = map(lambda pInfo: (pInfo, userGetter(pInfo.dbID)), candidates.itervalues())
        sortedList = sorted(mapping, cmp=getUnitCandidatesComparator())
        for pInfo, user in sortedList:
            dbID = pInfo.dbID
            self.__mapping[dbID] = len(self.__list)
            self.__list.append(makePlayerVO(pInfo, user, colorGetter, isPlayerSpeaking(dbID)))

        return

    def emptyItem(self):
        return {}

    def hasCandidate(self, dbID):
        return dbID in self.__mapping.keys()

    def rebuild(self, candidates):
        self.buildList(candidates)
        self.refresh()

    def setOnline(self, pInfo):
        dbID = pInfo.dbID
        if self.hasCandidate(dbID):
            self.__list[self.__mapping[dbID]]['isOffline'] = pInfo.isOffline()
            self.refresh()


class ManualSearchDataProvider(DAAPIDataProvider):

    def __init__(self):
        super(ManualSearchDataProvider, self).__init__()
        self.clear()
        self.__selectedIdx = -1

    @unitFunctionalProperty
    def unitFunctional(self):
        return None

    def fini(self):
        self.clear()
        self._dispose()

    def clear(self):
        self.__list = []
        self.__mapping = {}

    def getUnit(self, index):
        cfdUnitID = 0
        if index >= 0:
            try:
                cfdUnitID = self.__list[index]['cfdUnitID']
            except IndexError:
                LOG_ERROR('Item not found', index)

        if cfdUnitID:
            vo = makeUnitShortVO(self.unitFunctional, cfdUnitID)
        else:
            vo = None
        return (cfdUnitID, vo)

    def updateItems(self, diff):
        self.flashObject.update(diff)

    @property
    def collection(self):
        return self.__list

    def requestUpdatedItemsHandler(self, indexes):
        return filter(lambda item: item[0] in indexes, enumerate(self.__list))

    def emptyItem(self):
        return None

    def buildList(self, selectedID, result):
        self.clear()
        userGetter = storage_getter('users')().getUser
        colorGetter = g_settings.getColorScheme('rosters').getColors
        pNameGetter = g_lobbyContext.getPeripheryName
        ratingFormatter = BigWorld.wg_getIntegralFormat
        selectedIdx = -1
        for unitItem in result:
            creator = unitItem.creator
            if creator:
                dbID = creator.dbID
                creatorVO = makePlayerVO(creator, userGetter(dbID), colorGetter)
            else:
                creatorVO = None
            cfdUnitID = unitItem.cfdUnitID
            index = len(self.__list)
            if cfdUnitID == selectedID:
                selectedIdx = index
            else:
                self.__mapping[cfdUnitID] = index
                self.__list.append({'cfdUnitID': cfdUnitID,
                 'unitMgrID': unitItem.unitMgrID,
                 'creator': creatorVO,
                 'rating': ratingFormatter(unitItem.rating),
                 'playersCount': unitItem.playersCount,
                 'commandSize': unitItem.commandSize,
                 'inBattle': unitItem.state.isInArena(),
                 'isFreezed': unitItem.state.isLocked(),
                 'isRestricted': unitItem.isRosterSet,
                 'peripheryID': unitItem.peripheryID,
                 'server': pNameGetter(unitItem.peripheryID)})

        return selectedIdx

    def rebuildList(self, selectedID, result):
        selectedIdx = self.buildList(selectedID, result)
        self.refresh()
        return selectedIdx

    def rebuildIndexes(self):
        self.__mapping = dict(map(lambda item: (item[1]['cfdUnitID'], item[0]), enumerate(self.__list)))

    def updateList(self, selectedID, result):
        isFullUpdate, diff = False, []
        selectedIndex = None
        userGetter = storage_getter('users')().getUser
        colorGetter = g_settings.getColorScheme('rosters').getColors
        ratingFormatter = BigWorld.wg_getIntegralFormat
        result = set(result)
        removed = set(filter(lambda item: item[1] is None, result))
        isFullUpdate = len(removed)
        for cfdUnitID, unitItem in removed:
            index = self.__mapping.pop(cfdUnitID, None)
            if index is not None:
                self.__list.pop(index)
                if cfdUnitID == selectedID:
                    selectedIndex = -1
                else:
                    self.rebuildIndexes()

        if isFullUpdate:
            updated = result.difference(removed)
        else:
            updated = result
        for cfdUnitID, unitItem in updated:
            try:
                index = self.__mapping[cfdUnitID]
                item = self.__list[index]
            except (KeyError, IndexError):
                LOG_ERROR('Item not found', unitItem)
                continue

            creator = unitItem.creator
            if creator:
                dbID = creator.dbID
                creatorVO = makePlayerVO(creator, userGetter(dbID), colorGetter)
            else:
                creatorVO = None
            item.update({'creator': creatorVO,
             'rating': ratingFormatter(unitItem.rating),
             'playersCount': unitItem.playersCount,
             'commandSize': unitItem.commandSize,
             'inBattle': unitItem.state.isInArena(),
             'isFreezed': unitItem.state.isLocked(),
             'isRestricted': unitItem.isRosterSet})
            diff.append(index)

        if selectedIndex is None and selectedID in self.__mapping:
            selectedIndex = self.__mapping[selectedID]
        if isFullUpdate:
            self.refresh()
        elif len(diff):
            self.updateItems(diff)
        return selectedIndex