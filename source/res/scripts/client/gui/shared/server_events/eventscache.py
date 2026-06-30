# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/server_events/EventsCache.py
# Compiled at: 2014-01-24 02:45:33
import math
import sys
import zlib
import pickle
from collections import defaultdict
import BigWorld
from Event import Event
from adisp import async
from helpers import isPlayerAccount
from items import getTypeOfCompactDescr
from gui.shared import events
from gui.shared.server_events.modifiers import ACTION_SECTION_TYPE, ACTION_MODIFIER_TYPE
from debug_utils import LOG_ERROR, LOG_CURRENT_EXCEPTION, LOG_DEBUG
from gui.shared.utils.requesters.QuestsProgress import QuestsProgress
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.server_events.event_items import Quest, Action

class _EventsCache(object):

    def __init__(self):
        self.__progress = QuestsProgress()
        self.__waitForSync = False
        self.__invalidateCbID = None
        self.__cache = defaultdict(dict)
        self.__actionsCache = defaultdict(lambda : defaultdict(dict))
        self.onSyncStarted = Event()
        self.onSyncCompleted = Event()
        return

    def init(self):
        pass

    def fini(self):
        self.onSyncStarted.clear()
        self.onSyncCompleted.clear()
        self.__clearInvalidateCallback()

    @property
    def waitForSync(self):
        return self.__waitForSync

    @property
    def questsProgress(self):
        return self.__progress

    @async
    def update(self, diff=None, callback=None):
        isNeedToInvalidate = True
        isQPUpdated = False
        isNeedToClearItemsCaches = False
        if diff is not None:
            isNeedToInvalidate = 'cache' in diff and (('eventsData', '_r') in diff['cache'] or 'eventsData' in diff['cache'])
            isQPUpdated = 'quests' in diff
            hasVehicleUnlocks = False
            for intCD in diff.get('stats', {}).get('unlocks', set()):
                if getTypeOfCompactDescr(intCD) == GUI_ITEM_TYPE.VEHICLE:
                    hasVehicleUnlocks = True
                    break

            isNeedToClearItemsCaches = 'inventory' in diff and GUI_ITEM_TYPE.VEHICLE in diff['inventory'] or hasVehicleUnlocks
        if isNeedToInvalidate:
            self.__invalidateData(callback)
            return
        else:
            if isNeedToClearItemsCaches:
                self.__clearQuestsItemsCache()
            if isQPUpdated:
                self.__updateQuestProgress(diff, callback)
            else:
                callback(True)
            return

    def getQuests(self, filterFunc=None):
        quests = self.__getQuestsData()
        filterFunc = filterFunc or (lambda a: True)
        result = {}
        for qID, qData in quests.iteritems():
            q = self._makeQuest(qID, qData)
            if q.getDestroyingTimeLeft() <= 0:
                continue
            if not filterFunc(q):
                continue
            result[qID] = q

        children, parents = self._makeQuestsRelations(result)
        for qID, q in result.iteritems():
            if qID in children:
                q.setChildren(children[qID])
            if qID in parents:
                q.setParents(parents[qID])

        return result

    def getActions(self, filterFunc=None):
        actions = self.__getActionsData()
        filterFunc = filterFunc or (lambda a: True)
        result = {}
        for aData in actions:
            if 'id' in aData:
                a = self._makeAction(aData['id'], aData)
                if not filterFunc(a):
                    continue
                result[a.getID()] = a

        return result

    def getEvents(self, filterFunc=None):
        svrEvents = self.getQuests(filterFunc)
        svrEvents.update(self.getActions(filterFunc))
        return svrEvents

    def getCurrentEvents(self):
        return self.getEvents(lambda q: q.getStartTimeLeft() <= 0 < q.getFinishTimeLeft())

    def getFutureEvents(self):
        return self.getEvents(lambda q: q.getStartTimeLeft() > 0)

    def getItemAction(self, item, isBuying=True):
        result = []
        type = ACTION_MODIFIER_TYPE.DISCOUNT if isBuying else ACTION_MODIFIER_TYPE.SELLING
        itemTypeID = item.itemTypeID
        nationID = item.nationID
        intCD = item.intCD
        values = self.__actionsCache[ACTION_SECTION_TYPE.ALL][type].get(itemTypeID, {}).get(nationID, tuple())
        for (type, value), actionID in values:
            if item.isPremium and type == 'creditsPriceMultiplier':
                continue
            result.append((value, actionID))

        result.extend(self.__actionsCache[ACTION_SECTION_TYPE.ITEM][type].get(itemTypeID, {}).get(intCD, tuple()))
        return result

    def getEconomicsAction(self, name):
        return self.__actionsCache[ACTION_SECTION_TYPE.ECONOMICS][ACTION_MODIFIER_TYPE.DISCOUNT].get(name, tuple())

    def getCamouflageAction(self, vehicle):
        return self.__actionsCache[ACTION_SECTION_TYPE.CUSTOMIZATION][ACTION_MODIFIER_TYPE.DISCOUNT].get(vehicle.intCD, tuple())

    def getEmblemsAction(self, group):
        return self.__actionsCache[ACTION_SECTION_TYPE.CUSTOMIZATION][ACTION_MODIFIER_TYPE.DISCOUNT].get(group, tuple())

    def _onResync(self, *args):
        self.__invalidateData()

    def _makeQuest(self, qID, qData):
        storage = self.__cache['quests']
        if qID in storage:
            return storage[qID]
        q = storage[qID] = Quest(qID, qData, self.__progress.getQuestProgress(qID))
        return q

    def _makeAction(self, aID, aData):
        storage = self.__cache['actions']
        if aID in storage:
            return storage[aID]
        a = storage[aID] = Action(aID, aData)
        return a

    @classmethod
    def _makeQuestsRelations(cls, quests):
        makeTokens = defaultdict(list)
        needTokens = defaultdict(list)
        for qID, q in quests.iteritems():
            tokens = q.getBonuses().get('tokens')
            if tokens is not None:
                for t in tokens.getTokens():
                    makeTokens[t].append(qID)

            else:
                tokenCond = q.getConditions().get('/preBattle/account/token')
                if tokenCond is not None:
                    needTokens[qID].extend(tokenCond.getTokens())

        children = defaultdict(dict)
        for parentID, tokensIDs in needTokens.iteritems():
            for tokenID in tokensIDs:
                children[parentID][tokenID] = makeTokens.get(tokenID, [])

        parents = defaultdict(dict)
        for parentID, tokens in children.iteritems():
            for tokenID, chn in tokens.iteritems():
                for childID in chn:
                    parents[childID][tokenID] = [parentID]

        return (children, parents)

    def __invalidateData(self, callback=lambda *args: None):

        def cbWrapper(*args):
            self.__waitForSync = False
            self.onSyncCompleted()
            callback(*args)

        self.__clearCache()
        self.__clearInvalidateCallback()
        self.__waitForSync = True
        self.onSyncStarted()

        def mergeValues(a, b):
            result = list(a)
            result.extend(b)
            return result

        for action in self.getActions().itervalues():
            for modifier in action.getModifiers():
                section = modifier.getSection()
                type = modifier.getType()
                itemType = modifier.getItemType()
                values = modifier.getValues(action)
                currentSection = self.__actionsCache[section][type]
                if itemType is not None:
                    currentSection = currentSection.setdefault(itemType, {})
                else:
                    for k in values:
                        if k in currentSection:
                            currentSection[k] = mergeValues(currentSection[k], values[k])
                        else:
                            currentSection[k] = values[k]

        self.__progress.request()(cbWrapper)
        minFinishTimeLeft = sys.maxint
        for q in self.getCurrentEvents().itervalues():
            minFinishTimeLeft = min(minFinishTimeLeft, q.getFinishTimeLeft())

        for q in self.getFutureEvents().itervalues():
            minFinishTimeLeft = min(minFinishTimeLeft, q.getStartTimeLeft())

        if minFinishTimeLeft != sys.maxint:
            self.__loadInvalidateCallback(minFinishTimeLeft)
        from gui.shared import g_eventBus
        g_eventBus.handleEvent(events.LobbySimpleEvent(events.LobbySimpleEvent.EVENTS_UPDATED))
        return

    def __updateQuestProgress(self, diff, callback=lambda *args: None):
        if 'quests' not in diff:
            return
        else:
            self.__waitForSync = True
            self.onSyncStarted()
            quests = self.__cache['quests']
            qDiff = diff['quests']
            for qID in qDiff.iterkeys():
                quests.pop(qID, None)

            def cbWrapper(*args):
                self.__waitForSync = False
                self.onSyncCompleted()
                callback(*args)

            self.__progress.request()(cbWrapper)
            return

    def __clearQuestsItemsCache(self):
        for qID, q in self.getQuests().iteritems():
            q.accountReqs.clearItemsCache()
            q.vehicleReqs.clearItemsCache()

    @classmethod
    def __getEventsData(cls, eventsTypeName):
        try:
            if isPlayerAccount():
                if eventsTypeName in BigWorld.player().eventsData:
                    return pickle.loads(zlib.decompress(BigWorld.player().eventsData[eventsTypeName]))
                return {}
            LOG_ERROR('Trying to get quests data from not account player', BigWorld.player())
        except Exception:
            LOG_CURRENT_EXCEPTION()

        return {}

    def __getQuestsData(self):
        return self.__getEventsData('questsClientData')

    def __getActionsData(self):
        return self.__getEventsData('actionsClientData')

    def __loadInvalidateCallback(self, duration):
        LOG_DEBUG('load quest window invalidation callback (secs)', duration)
        self.__clearInvalidateCallback()
        self.__invalidateCbID = BigWorld.callback(math.ceil(duration), self.__invalidateData)

    def __clearInvalidateCallback(self):
        if self.__invalidateCbID is not None:
            BigWorld.cancelCallback(self.__invalidateCbID)
            self.__invalidateCbID = None
        return

    def __clearCache(self):
        for storage in self.__cache.itervalues():
            storage.clear()


g_eventsCache = _EventsCache()