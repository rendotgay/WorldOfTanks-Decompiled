# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/server_events/conditions.py
# Compiled at: 2013-12-09 05:09:17
import sys
import operator
import constants
from helpers import getLocalizedData
from debug_utils import LOG_DEBUG
from gui.shared import g_itemsCache, REQ_CRITERIA
from gui.shared.utils import CONST_CONTAINER

class RELATIONS(CONST_CONTAINER):
    GT = 'greater'
    LS = 'less'
    EQ = 'equal'
    LSQ = 'lessOrEqual'
    GTQ = 'greaterOrEqual'


class AvailabilityCheckAbstract(object):

    def isAvailable(self):
        return True


class SimpleCondition(object):

    def __init__(self, name, value, quest):
        self._name = name
        self._value = value
        self._progress = self._parseProgress(value, quest)
        self.__cachedValue = None
        return

    def getName(self):
        return self._name

    def getValue(self):
        return self._value

    def getProgress(self):
        return self._progress

    def parse(self):
        return self._parse()

    def isShowInGUI(self):
        return False

    def getProgressDiff(self, pPrev, pCur):
        return None

    def _parse(self):
        return str(self._value)

    def _parseProgress(self, value, quest):
        return None

    def _parseGroupedProgress(self, optName, value, quest):
        groupByKey, current, total, otherProgs = (None,
         0,
         value,
         [])
        groupBy = quest.getCumulativeGroup()
        if groupBy is None:
            current, otherProgs = quest.getProgressData().get(None, {}).get(optName, 0), []
        else:
            bonusLimit = quest.getBonusLimit() or sys.maxint
            progresses = []
            for gByKey, progress in quest.getProgressData().iteritems():
                if progress.get('bonusCount', 0) < bonusLimit:
                    progresses.append((gByKey, progress.get(optName, 0), progress))

            progresses = sorted(progresses, key=operator.itemgetter(1), reverse=True)
            if len(progresses):
                groupByKey, current, progress = progresses[0]
                otherProgs = tuple((k for k, _, _ in progresses[1:]))
        return (groupByKey,
         min(current, total),
         total,
         otherProgs)

    @classmethod
    def _parseRelation(cls, value):
        res = set(RELATIONS.ALL()) & set(value.keys())
        return res.pop() if len(res) else None


class MetaCondition(SimpleCondition):

    def isShowInGUI(self):
        return True

    def _parse(self):
        return getLocalizedData({'value': self._value}, 'value')


class VehsCondition(SimpleCondition):

    def __init__(self, name, value, quest, isNegate=False, isPremium=None):
        self._relation = self._parseRelation(value)
        super(VehsCondition, self).__init__(name, value, quest)
        self._isNegate = isNegate
        self._isPremium = isPremium

    def isShowInGUI(self):
        return True

    def _getCustomFilter(self):
        return REQ_CRITERIA.EMPTY

    def _getFilterCriteria(self):
        criteria = ~REQ_CRITERIA.SECRET | self._getCustomFilter()
        if self._isPremium is not None:
            if self._isPremium:
                criteria |= REQ_CRITERIA.VEHICLE.PREMIUM
            else:
                criteria |= ~REQ_CRITERIA.VEHICLE.PREMIUM
        if 'types' in self._value:
            criteria |= REQ_CRITERIA.VEHICLE.SPECIFIC_BY_CD(self._value['types']['value'])
        else:
            if 'nations' in self._value:
                criteria |= REQ_CRITERIA.NATIONS(self._value['nations']['value'])
            if 'levels' in self._value:
                criteria |= REQ_CRITERIA.VEHICLE.LEVELS(self._value['levels']['value'])
            if 'classes' in self._value:
                classes = [ name for name, index in constants.VEHICLE_CLASS_INDICES.items() if index in self._value['classes']['value'] ]
                criteria |= REQ_CRITERIA.VEHICLE.CLASSES(classes)
        if self._isNegate:
            criteria = ~criteria
        return criteria

    def _parse(self):
        return sorted(g_itemsCache.items.getVehicles(self._getFilterCriteria()).itervalues())


class VehsOwnedCondition(VehsCondition, AvailabilityCheckAbstract):

    def isAvailable(self):
        for v in self.parse():
            if not v.isInInventory:
                return False

        return True


class VehsUnlockedCondition(VehsCondition, AvailabilityCheckAbstract):

    def isAvailable(self):
        for v in self.parse():
            if not v.isUnlocked:
                return False

        return True


class VehsKillsCondition(VehsCondition):

    def getProgressDiff(self, pPrev, pCur):
        return pCur.get('vehicleKills', 0) - pPrev.get('vehicleKills', 0)

    def _parseProgress(self, value, quest):
        groupByKey, current, total, otherProgs = self._parseGroupedProgress('vehicleKills', value.get(self._relation, {}).get('value', 0), quest)
        return (groupByKey,
         current,
         total,
         'kills',
         otherProgs)


class VehsDescrCondition(VehsCondition):

    def __init__(self, name, value, quest):
        super(VehsDescrCondition, self).__init__(name, value, quest)
        self._isPremium = None
        vehData = quest._data['conditions']['preBattle']['vehicle']
        if 'and' in vehData and 'premium' in vehData['and']:
            self._isPremium = vehData['and']['premium'].get('value')
        elif 'not' in vehData and 'premium' in vehData['not']:
            self._isPremium = vehData['not']['premium'].get('value')
        return

    def _getCustomFilter(self):
        if self._isPremium is not None:
            if self._isPremium:
                return REQ_CRITERIA.VEHICLE.PREMIUM
            else:
                return ~REQ_CRITERIA.VEHICLE.PREMIUM
        return REQ_CRITERIA.EMPTY


class VehicleCondition(SimpleCondition, AvailabilityCheckAbstract):

    def __init__(self, name, value, quest):
        super(VehicleCondition, self).__init__(name, value, quest)
        self._criteria = ~REQ_CRITERIA.SECRET

    def isShowInGUI(self):
        return True

    def isAvailable(self):
        vehs = self.parse()
        if not len(vehs):
            return True
        for v in vehs:
            if v.isInInventory:
                return True

        return False

    def _parse(self):
        self._criteria = ~REQ_CRITERIA.SECRET
        return sorted(g_itemsCache.items.getVehicles(self._criteria).itervalues()) if self.__parseVehs(self._value) else []

    def __parseVehs(self, value, isNegate=False, isPremium=None):
        if not len(value):
            return False
        else:
            if isPremium is None:
                isPremium = value.get('premium', {}).get('value')
            else:
                for n, v in value.iteritems():
                    if n == 'not':
                        self.__parseVehs(v, isNegate=True, isPremium=isPremium)
                    if n == 'and':
                        self.__parseVehs(v)
                    if n.startswith('vehicleDescr'):
                        self._criteria |= self.__getCriteria(v, isNegate=isNegate, isPremium=isPremium)

                return True

    @classmethod
    def __getCriteria(cls, vehDescrValue, isNegate=False, isPremium=None):
        return VehsCondition('vehicleDescr', vehDescrValue, None, isNegate=isNegate, isPremium=isPremium)._getFilterCriteria()


class BattlesCondition(SimpleCondition):

    def __init__(self, name, value, quest):
        super(BattlesCondition, self).__init__(name, value, quest)
        self._isNeedWin = False

    def getProgressDiff(self, pPrev, pCur):
        return pCur.get('battlesCount', 0) - pPrev.get('battlesCount', 0)

    def _parseProgress(self, value, quest):
        self._isNeedWin = quest._data.get('conditions', {}).get('postBattle', {}).get('win', False)
        label = 'battles' if not self._isNeedWin else 'wins'
        groupByKey, current, total, otherProgs = self._parseGroupedProgress('battlesCount', value.get('value', 0), quest)
        return (groupByKey,
         current,
         total,
         label,
         otherProgs)


class CumulativeCondition(SimpleCondition):

    def getProgressDiff(self, pPrev, pCur):
        if self._progress is None:
            return 0
        else:
            _, _, _, optName, _ = self._progress
            return pCur.get(optName, 0) - pPrev.get(optName, 0)

    def _parseProgress(self, value, quest):
        optName, optVal = value.get('value', (None, 0))
        if optName is None:
            return
        else:
            if quest.isCumulativeUnit():
                optName = 'unit_%s' % optName
            else:
                groupByKey, current, total, otherProgs = self._parseGroupedProgress(optName, optVal, quest)
                return (groupByKey,
                 current,
                 total,
                 optName,
                 otherProgs)


class PremiumCondition(SimpleCondition):

    def _parse(self):
        return self._value.get('value') if self._value is not None else None


class TokenCondition(SimpleCondition):

    def __init__(self, name, value, event):
        super(TokenCondition, self).__init__(name, value, event)
        self.__extTokens = []

    def getTokens(self):
        result = list(self.__extTokens)
        data = self.parse()
        if data is not None:
            result.append(data)
        return result

    def addTokens(self, tokens):
        self.__extTokens.extend(tokens)

    def _parse(self):
        return self._value.get('id', {'value': None}).get('value') if self._value is not None else None


_CONDITIONS = {'meta': MetaCondition,
 'vehicle': VehicleCondition,
 'vehicleKills': VehsKillsCondition,
 'vehiclesUnlocked': VehsUnlockedCondition,
 'vehiclesOwned': VehsOwnedCondition,
 'battles': BattlesCondition,
 'cumulative': CumulativeCondition,
 'premium': PremiumCondition,
 'token': TokenCondition}

def getConditionObj(name, value, quest):
    if name in _CONDITIONS:
        if len(value):
            return _CONDITIONS[name](name, value, quest)
    return None