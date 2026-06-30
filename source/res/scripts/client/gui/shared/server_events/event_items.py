# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/server_events/event_items.py
# Compiled at: 2014-01-29 04:40:28
import operator
import time
import uuid
from datetime import datetime
from abc import ABCMeta
from collections import defaultdict
from helpers import getLocalizedData, i18n, time_utils
from debug_utils import LOG_DEBUG, LOG_WARNING
from gui import makeHtmlString, GUI_NATIONS_ORDER_INDEX
from gui.shared.server_events import formatters
from gui.shared.server_events.bonuses import getBonusObj
from gui.shared.server_events.conditions import getConditionObj
from gui.shared.server_events.modifiers import getModifierObj, compareModifiers
from gui.shared.server_events2 import conditions
from gui.shared.gui_items.Vehicle import VEHICLE_TYPES_ORDER_INDICES
from gui.Scaleform.locale.QUESTS import QUESTS

class _ActivityIntervalsIterator(object):
    WEEK_START = 1
    WEEK_END = 7
    ONE_DAY = 86400
    WHOLE_DAY_INTERVAL = (1, ONE_DAY)

    def __init__(self, currentTime, currentDay, weekDays=None, timeIntervals=None):
        self._currentTime = currentTime
        self._currentDay = currentDay
        self._timeIntervals = timeIntervals or [self.WHOLE_DAY_INTERVAL]
        self._weekDays = weekDays or set(range(self.WEEK_START, self.WEEK_END + 1))
        self._timeLeft = 0

    def __iter__(self):
        return self

    def next(self):
        interval = None
        if self._currentDay in self._weekDays:
            interval = self.__trySearchValidTimeInterval(self._currentTime)
        if interval is not None:
            self._timeLeft += interval[0] - self._currentTime
            self._currentTime = interval[1]
        else:
            self._currentDay += 1
            self._timeLeft += self.ONE_DAY - self._currentTime
            while True:
                if self._currentDay > self.WEEK_END:
                    self._currentDay = self.WEEK_START
                if self._currentDay in self._weekDays:
                    break
                self._currentDay += 1
                self._timeLeft += self.ONE_DAY

            interval = self.__trySearchValidTimeInterval(0)
            if interval is not None:
                self._timeLeft += interval[0]
                self._currentTime = interval[1]
            else:
                self._currentTime = 0
                interval = self.WHOLE_DAY_INTERVAL
        timeLeft = self._timeLeft
        self._timeLeft += interval[1] - interval[0]
        return (timeLeft, interval)

    def __trySearchValidTimeInterval(self, curTime):
        for low, high in self._timeIntervals:
            if curTime < low <= high:
                return (low, high)

        return None


class ConditionsParser(object):
    LOGICAL_OPS = {'and': conditions.AndGroup,
     'or': conditions.OrGroup}
    NEGATIVE_OP = 'not'

    def __init__(self, section):
        self._section = section
        self._rootNode = None
        return

    def getConditions(self):
        if self._rootNode is None:
            self._rootNode = self._parse()
        return self._rootNode

    def clearCache(self):
        self._rootNode = None
        return

    def forEachNodeInTree(self, handler):
        assert handler is not None
        self.__forEachNode(self.getConditions(), handler)
        return

    def format(self, svrEvents):
        conds = self.getConditions()
        return formatters.packTopLevelContainer(subBlocks=conds._formatSubBlocks(svrEvents)) if conds is not None else None

    def _handleCondition(self, name, data):
        return None

    def _parse(self):
        if len(self._section) <= 0:
            return None
        else:
            startParsingPoint = self._section
            unionOps = set(self.LOGICAL_OPS.keys()).intersection(dict(self._section).keys())
            if len(unionOps):
                rootGroup = self.LOGICAL_OPS[unionOps.pop()]()
                startParsingPoint = self._section[0][1]
            else:
                rootGroup = conditions.AndGroup()
            self.__parse(startParsingPoint, rootGroup)
            return rootGroup

    def __parse(self, section, group, isNegative=False):
        for nodeName, nodeData in section:
            newNode = None
            if nodeName in self.LOGICAL_OPS:
                newNode = self.LOGICAL_OPS[nodeName](isNegative)
                self.__parse(nodeData, newNode)
            elif nodeName == self.NEGATIVE_OP:
                self.__parse(nodeData, group, True)
            else:
                newNode = self._handleCondition(nodeName, nodeData)
                if newNode is not None and isNegative:
                    newNode.negate()
            newNode is not None and group.add(newNode)
            continue

        return

    def __forEachNode(self, group, handler):
        if group is None:
            return
        else:
            for node in group.items:
                if isinstance(node, conditions._ConditionsGroup):
                    self.__forEachNode(node, handler)
                else:
                    handler(node)

            return


class AccountRequirements(ConditionsParser):

    def __init__(self, section):
        super(AccountRequirements, self).__init__(section)
        self._hasIgrCondition = False

    def clearItemsCache(self):
        self.forEachNodeInTree(lambda node: node.clearItemsCache())

    def _handleCondition(self, name, data):
        if name == 'token':
            return conditions.Token(data)
        if name == 'premium':
            return conditions.PremiumAccount(data)
        if name == 'inClan':
            return conditions.InClan(data)
        if name == 'igrType':
            self._hasIgrCondition = True
            return conditions.IGR(data)
        if name == 'GR':
            return conditions.GlobalRating(data)
        if name == 'dossier':
            return conditions.AccountDossierValue(data)
        if name == 'vehiclesUnlocked':
            return conditions.VehiclesUnlocked(data)
        return conditions.VehiclesOwned(data) if name == 'vehiclesOwned' else None

    def isAvailable(self):
        conds = self.getConditions()
        return conds.isAvailable() if conds is not None else True

    def hasIGRCondition(self):
        self.getConditions()
        return self._hasIgrCondition

    def format(self, svrEvents):
        conds = self.getConditions()
        return formatters.packTopLevelContainer(title=i18n.makeString('#quests:details/tasks/requirements/accountLabel'), subBlocks=conds._formatSubBlocks(svrEvents)) if conds is not None else None


class VehicleRequirements(ConditionsParser):

    def clearItemsCache(self):
        self.forEachNodeInTree(lambda node: node.clearItemsCache())

    def isAvailable(self, vehicle):
        conds = self.getConditions()
        return conds.isAvailable(vehicle) if conds is not None else True

    def isAnyVehicleAcceptable(self):
        results = set()

        def handler(node):
            if node.getName() == 'vehicleDescr':
                results.add(node.isAnyVehicleAcceptable())
            elif node.getName() in ('premiumVehicle', 'hasReceivedMultipliedXP'):
                results.add(False)

        self.forEachNodeInTree(handler)
        return False not in results

    def getSuitableVehicles(self):
        from gui.shared import g_itemsCache, REQ_CRITERIA
        invVehs = g_itemsCache.items.getVehicles(REQ_CRITERIA.INVENTORY).itervalues()
        return [ v for v in invVehs if self.isAvailable(v) ]

    def format(self, svrEvents):
        conds = self.getConditions()
        if conds is None:
            subBlocks = [formatters.packTextBlock(i18n.makeString('#quests:details/requirements/vehicle/any'))]
        else:
            subBlocks = conds._formatSubBlocks(svrEvents)
        title, note = i18n.makeString('#quests:details/tasks/requirements/vehicleLabel'), ''
        if self.getConditions():
            vehDescr = self.getConditions().find('vehicleDescr')
            if vehDescr is not None:
                note = makeHtmlString('html_templates:lobby/quests', 'vehicleDescrLabel', {'count': len(self.getSuitableVehicles()),
                 'total': len(vehDescr.getVehiclesList())})
        return formatters.packTopLevelContainer(title=title, note=note, subBlocks=subBlocks)

    def _handleCondition(self, name, data):
        if name == 'premium':
            return conditions.PremiumVehicle(data)
        if name == 'hasReceivedMultipliedXP':
            return conditions.XPMultipliedVehicle(data)
        if name == 'dossier':
            return conditions.VehicleDossierValue(data)
        return conditions.VehicleDescr(data, self) if name == 'vehicleDescr' else None


class PreBattleConditions(ConditionsParser):

    def _handleCondition(self, name, data):
        if name == 'bonusTypes':
            return conditions.BattleBonusType(data)
        if name == 'isSquad':
            return conditions.BattleSquad(data)
        if name == 'camouflageKind':
            return conditions.BattleCamouflage(data)
        return conditions.BattleMap(data) if name == 'geometryNames' else None

    def format(self, svrEvents):
        conds = self.getConditions()
        return conds._formatSubBlocks(svrEvents) if conds is not None else []


class PostBattleConditions(ConditionsParser):

    def _handleCondition(self, name, data):
        if name == 'win':
            return conditions.Win(data)
        elif name == 'isAlive':
            return conditions.Survive(data)
        elif name == 'achievements':
            return conditions.Achievements(data)
        elif name == 'vehicleKills':
            return conditions.VehicleKills(data)
        elif name == 'clanKills':
            return None
        elif name == 'results':
            return conditions.BattleResults(data)
        else:
            return conditions.UnitResults(data) if name == 'unit' else None

    def format(self, svrEvents):
        conds = self.getConditions()
        return conds._formatSubBlocks(svrEvents) if conds is not None else []


class BonusConditions(ConditionsParser):

    def __init__(self, section, progress):
        super(BonusConditions, self).__init__(section)
        dictSec = dict(section)
        self._isDaily = conditions._getNodeValue(dictSec, 'daily', False)
        self._bonusLimit = conditions._getNodeValue(dictSec, 'bonusLimit')
        self._groupBy = conditions._getNodeValue(dictSec, 'groupBy')
        self._inRow = conditions._getNodeValue(dictSec, 'inrow', False)
        self._progress = progress

    def isDaily(self):
        return self._isDaily

    def getBonusLimit(self):
        return self._bonusLimit

    def getGroupByValue(self):
        return self._groupBy

    def isInRow(self):
        return self._inRow

    def getProgress(self):
        return self._progress

    def getAvgProgressPerGroup(self, pCur=None, pPrev=None):
        root = self.getConditions()
        if root is None:
            return []
        else:
            countOfCumulatives = 0
            result = defaultdict(list)
            for cond in root.items:
                if isinstance(cond, conditions._Cumulativable):
                    countOfCumulatives += 1
                    for groupByKey, (current, total, _, isCompleted) in cond.getProgressPerGroup(pCur, pPrev).iteritems():
                        result[groupByKey].append(current / float(total))

            avgProgressesPerGroup = []
            for groupByKey, values in result.iteritems():
                avgProgressesPerGroup.append((groupByKey, int(round(100.0 * sum(values) / countOfCumulatives))))

            return sorted(avgProgressesPerGroup, key=operator.itemgetter(1), reverse=True)

    def format(self, svrEvents):
        result = []
        conds = self.getConditions()
        if conds is not None:
            for c in conds.items:
                if isinstance(c, conditions._Cumulativable) and self.getGroupByValue() is None:
                    fmtVal = c.formatByGroup(svrEvents, None)
                else:
                    fmtVal = c.format(svrEvents)
                result.extend(fmtVal)

        return result

    def formatGroupByProgresses(self, svrEvents):
        battlesLeft = {}
        groups = defaultdict(list)
        conds = self.getConditions()
        if conds is not None:
            for c in conds.items:
                if isinstance(c, conditions._Cumulativable):
                    for groupByKey, (current, total, _, _) in c.getProgressPerGroup().iteritems():
                        groups[groupByKey].extend(c.formatByGroup(svrEvents, groupByKey))
                        if c.getName() == 'battles':
                            battlesLeft[groupByKey] = total - current

        result = []
        for groupByKey, groupConds in groups.iteritems():
            result.append(self.__packGroupByBlock(self.getGroupByValue(), groupByKey, battlesLeft.get(groupByKey), self.isInRow(), conds=formatters.indexing(groupConds)))

        return map(lambda (_, v): v, sorted(result, key=operator.itemgetter(0)))

    def _handleCondition(self, name, data):
        if name == 'battles':
            return conditions.BattlesCount(data, self)
        if name == 'vehicleKills':
            return conditions.VehicleKillsCumulative(data, self)
        if name == 'cumulative':
            return [ conditions.CumulativeResult((data,), self) for data in data ]
        if name == 'unit':
            return [ conditions.CumulativeResult((data,), self, isUnit=True) for data in dict(data)['cumulative'] ]

    @classmethod
    def __packGroupByBlock(cls, groupByValue, groupByKey, battlesLeft, inrow, conds):
        from gui.shared import g_itemsCache
        if groupByValue == 'vehicle':
            vehicle = g_itemsCache.items.getItemByCD(groupByKey)
            return (vehicle, formatters.packGroupByVehicleConditions(g_itemsCache.items.getItemByCD(groupByKey), battlesLeft, inrow, conds))
        if groupByValue == 'nation':
            return (GUI_NATIONS_ORDER_INDEX[groupByKey], formatters.packGroupByNationConditions(groupByKey, battlesLeft, inrow, conds))
        if groupByValue == 'level':
            return (groupByValue, formatters.packGroupByLevelConditions(int(groupByKey.replace('level ', '')), battlesLeft, inrow, conds))
        return (VEHICLE_TYPES_ORDER_INDICES[groupByKey], formatters.packGroupByClassConditions(groupByKey, battlesLeft, inrow, conds)) if groupByValue == 'class' else None


class ServerEventAbstract(object):
    __metaclass__ = ABCMeta

    def __init__(self, eID, data):
        self._id = eID
        self._data = self._dataPreprocess(data)

    def getWeekDays(self):
        return self._data.get('weekDays', set())

    def getActiveTimeIntervals(self):
        return map(lambda (l, h): (l[0] * 3600 + l[1] * 60, h[0] * 3600 + h[1] * 60), self._data['activeTimeIntervals']) if 'activeTimeIntervals' in self._data else []

    def getID(self):
        return self._id

    def getType(self):
        return self._data.get('type', 0)

    def getStartTime(self):
        return time_utils.makeLocalServerTime(self._data['startTime']) if 'startTime' in self._data else time.time()

    def getFinishTime(self):
        return time_utils.makeLocalServerTime(self._data['finishTime']) if 'finishTime' in self._data else time.time()

    def getCreationTime(self):
        return time_utils.makeLocalServerTime(self._data['gStartTime']) if 'gStartTime' in self._data else time.time()

    def getDestroyingTime(self):
        return time_utils.makeLocalServerTime(self._data['gFinishTime']) if 'gFinishTime' in self._data else time.time()

    def getCreationTimeLeft(self):
        return self._getTimeLeft(self.getCreationTime())

    def getDestroyingTimeLeft(self):
        return self._getTimeLeft(self.getDestroyingTime())

    def getUserName(self):
        return getLocalizedData(self._data, 'name')

    def getDescription(self):
        return getLocalizedData(self._data, 'description')

    def getStartTimeLeft(self):
        return self._getTimeLeft(self.getStartTime())

    def getFinishTimeLeft(self):
        return self._getTimeLeft(self.getFinishTime())

    def isOutOfDate(self):
        return self.getFinishTimeLeft() <= 0

    def getUserType(self):
        pass

    def isIGR(self):
        return self._data.get('isIGR', False)

    def isCompleted(self):
        return False

    def getNearestActivityTimeLeft(self):
        timeLeft = None
        if self.getStartTimeLeft() > 0:
            timeLeft = (self.getStartTimeLeft(), (0, _ActivityIntervalsIterator.ONE_DAY))
        else:
            weekDays, timeIntervals = self.getWeekDays(), self.getActiveTimeIntervals()
            if len(weekDays) or len(timeIntervals):
                timeLeft = next(_ActivityIntervalsIterator(time_utils.getServerRegionalTimeCurrentDay(), time_utils.getServerRegionalWeekDay(), weekDays, timeIntervals))
        return timeLeft

    def isAvailable(self):
        if self.getStartTimeLeft() > 0:
            return (False, 'in_future')
        if self.isOutOfDate():
            return (False, 'out_of_date')
        if len(self.getWeekDays()) and time_utils.getServerRegionalWeekDay() not in self.getWeekDays():
            return (False, 'invalid_weekday')
        intervals = self.getActiveTimeIntervals()
        serverTime = time_utils.getServerRegionalTimeCurrentDay()
        if len(intervals):
            for low, high in intervals:
                if low <= serverTime <= high:
                    break
            else:
                return (False, 'invalid_time_interval')

        return (False, 'requirements') if not self._checkConditions() else (True, '')

    def getBonuses(self, getAll=False):
        return {}

    def _checkConditions(self):
        return True

    @classmethod
    def _getTimeLeft(cls, t):
        if t and datetime.utcfromtimestamp(t) > datetime.utcnow():
            delta = datetime.utcfromtimestamp(t) - datetime.utcnow()
            return delta.days * 3600 * 24 + delta.seconds

    def _dataPreprocess(self, data):
        return data


class Quest(ServerEventAbstract):

    def __init__(self, qID, data, progress=None):
        import copy
        tmpData = copy.deepcopy(data)
        super(Quest, self).__init__(qID, data)
        self._progress = progress
        self._children = {}
        self._parents = {}
        conds = dict(tmpData['conditions'])
        preBattle = dict(conds['preBattle'])
        self.accountReqs = AccountRequirements(preBattle['account'])
        self.vehicleReqs = VehicleRequirements(preBattle['vehicle'])
        self.bonusCond = BonusConditions(conds['bonus'], self.getProgressData())
        self.preBattleCond = PreBattleConditions(preBattle['battle'])
        self.postBattleCond = PostBattleConditions(conds['postBattle'])
        self.__conditions = None
        return

    def getUserType(self):
        return i18n.makeString(QUESTS.ITEM_TYPE_QUEST)

    def isDaily(self):
        bonus = self._data.get('conditions', {}).get('bonus', {})
        return 'daily' in bonus

    def getProgressExpiryTime(self):
        return self._data.get('progressExpiryTime', time.time())

    def isCompleted(self):
        groupBy = self.getCumulativeGroup()
        bonusLimit = self.getBonusLimit()
        return self.getBonusCount() >= self.getBonusLimit() if groupBy is None and bonusLimit is not None else super(Quest, self).isCompleted()

    def isAvailable(self):
        return super(Quest, self).isAvailable()

    def setChildren(self, children):
        self._children = children

    def getChildren(self):
        return self._children

    def setParents(self, parents):
        self._parents = parents

    def getParents(self):
        return self._parents

    def getCumulativeGroup(self):
        bonus = self._data.get('conditions', {}).get('bonus', {})
        return bonus.get('groupBy', {}).get('value')

    def isCumulativeUnit(self):
        bonus = self._data.get('conditions', {}).get('bonus', {})
        return 'unit' in bonus

    def getBonusCount(self):
        if self._progress is not None:
            groupBy = self.getCumulativeGroup()
            if groupBy is None:
                return self._progress.get(None, {}).get('bonusCount', 0)
            return sum((p.get('bonusCount', 0) for p in self._progress.itervalues()))
        else:
            return 0

    def getProgressData(self):
        return self._progress or {}

    def getProgress(self):
        for condName, cond in self.getConditions().iteritems():
            progress = cond.getProgress()
            if progress is not None and progress[1] < progress[2]:
                return progress

        return

    def getProgressDiff(self, pPrev, pCur):
        for condName, cond in self.getConditions().iteritems():
            progress = cond.getProgress()
            if progress is not None and progress[1] < progress[2]:
                diff = cond.getProgressDiff(pPrev, pCur)
                if diff is not None:
                    return diff

        return

    def getBonusLimit(self):
        bonus = self._data.get('conditions', {}).get('bonus', {})
        return bonus.get('bonusLimit', {}).get('value')

    def getBonuses(self, getAll=False):
        result = {}
        for n, v in self._data.get('bonus', {}).iteritems():
            if n == 'meta' and self.isIGR() and not getAll:
                continue
            b = getBonusObj(n, v)
            if b is not None:
                result[n] = b

        return result

    def getConditions(self):
        if self.__conditions is None:
            self.__conditions = self.__parseConditions(self._data.get('conditions', {}))
        return self.__conditions

    def clearCaches(self):
        self.__conditions = None
        return

    def _checkConditions(self):
        isAccAvailable = self.accountReqs.isAvailable()
        isVehAvailable = self.vehicleReqs.isAnyVehicleAcceptable() or len(self.vehicleReqs.getSuitableVehicles()) > 0
        return isAccAvailable and isVehAvailable

    def _dataPreprocess(self, data):
        result = {}
        self.__preprocessConditions(data.get('conditions', []), result)
        data['conditions'] = result
        return data

    def __preprocessConditions(self, conditions, result):
        for n, v in conditions:
            name = n
            if not isinstance(v, list):
                result[name] = v
            if n in ('token', 'vehicleDescr'):
                name = '%s%s' % (name, uuid.uuid4())
            else:
                result[name] = {}
                self.__preprocessConditions(v, result[name])

    def __parseConditions(self, data, rootPrefix=''):
        result = {}
        if isinstance(data, dict):
            for n, v in data.iteritems():
                if n.startswith('token'):
                    n = 'token'
                else:
                    name = rootPrefix
                    if n not in ('and', 'or'):
                        name = '%s/%s' % (name, n)
                    else:
                        c = getConditionObj(n, v, self)
                        if c is not None:
                            if n == 'token' and name in result:
                                result[name].addTokens(c.getTokens())
                            else:
                                result[name] = c
                        else:
                            result.update(self.__parseConditions(v, name))

        return result


class Action(ServerEventAbstract):

    def getUserType(self):
        return i18n.makeString(QUESTS.ITEM_TYPE_ACTION)

    def getModifiers(self):
        result = {}
        for stepData in self._data.get('steps'):
            mName = stepData.get('name')
            m = getModifierObj(mName, stepData.get('params'))
            if m is None:
                continue
            if mName in result:
                result[mName].update(m)
            else:
                result[mName] = m

        return sorted(result.itervalues(), key=operator.methodcaller('getName'), cmp=compareModifiers)