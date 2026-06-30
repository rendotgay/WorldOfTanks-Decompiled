# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/server_events2/conditions.py
# Compiled at: 2014-01-29 04:51:59
import weakref
import operator
from abc import ABCMeta, abstractmethod
import constants
import nations
import account_helpers
from debug_utils import LOG_WARNING, LOG_DEBUG
from helpers import i18n, int2roman
from items import vehicles
from gui import makeHtmlString
from gui.shared import g_itemsCache, REQ_CRITERIA
from gui.shared.utils import CONST_CONTAINER
from gui.shared.server_events import formatters

class RELATIONS(CONST_CONTAINER):
    GT = 'greater'
    LS = 'less'
    EQ = 'equal'
    NEQ = 'notEqual'
    LSQ = 'lessOrEqual'
    GTQ = 'greaterOrEqual'
    _OPPOSITE = {GT: LSQ,
     LS: GTQ,
     EQ: NEQ,
     NEQ: EQ,
     LSQ: GT,
     GTQ: LS}

    @classmethod
    def getOppositeRelation(cls, relation):
        return cls._OPPOSITE.get(relation)


class GROUP_TYPE(CONST_CONTAINER):
    OR = 'or'
    AND = 'and'


_SORT_ORDER = ('igrType', 'premiumAccount', 'token', 'inClan', 'GR', 'accountDossier', 'vehiclesUnlocked', 'vehiclesOwned', 'hasReceivedMultipliedXP', 'vehicleDossier', 'vehicleDescr', 'bonusTypes', 'isSquad', 'camouflageKind', 'geometryNames', 'win', 'isAlive', 'achievements', 'results', 'unitResults', 'vehicleKills', 'cumulative', 'vehicleKillsCumulative')
_SORT_ORDER_INDICES = dict(((name, idx) for idx, name in enumerate(_SORT_ORDER)))

def _handleRelation(relation, source, toCompare):
    if relation == RELATIONS.EQ:
        return source == toCompare
    if relation == RELATIONS.GT:
        return source > toCompare
    if relation == RELATIONS.GTQ:
        return source >= toCompare
    if relation == RELATIONS.LS:
        return source < toCompare
    if relation == RELATIONS.LSQ:
        return source <= toCompare
    LOG_WARNING('Unknown kind of values relation', relation, source, toCompare)
    return False


def _findRelation(condDataKeys):
    res = set(RELATIONS.ALL()) & set(condDataKeys)
    return res.pop() if len(res) else None


def _getNodeValue(node, key, default=None):
    if key in node:
        dNode = dict(node[key])
        if 'value' in dNode:
            return dNode['value']
    return default


def _prepareVehData(vehsList, predicate=None):
    predicate = predicate or (lambda *args: True)
    return map(lambda v: (v, (not v.isInInventory or predicate(v), None, None)), vehsList)


class _Negatable(object):
    __metaclass__ = ABCMeta

    @abstractmethod
    def negate(self):
        pass


class _Updatable(object):
    __metaclass__ = ABCMeta

    @abstractmethod
    def update(self, other, groupType):
        pass


class _AvailabilityCheckable(object):
    __metaclass__ = ABCMeta

    def isAvailable(self, *args, **kwargs):
        return self._isAvailable(*args, **kwargs)

    def _isAvailable(self, *args, **kwargs):
        return True


class _Condition(object):

    def __init__(self, name, data):
        super(_Condition, self).__init__()
        self._name = name
        self._data = data

    def getName(self):
        return self._name

    def getData(self):
        return self._data

    def clearItemsCache(self):
        pass

    def format(self, svrEvents):
        return self._format(svrEvents)

    def _format(self, svrEvents):
        return []


class _ConditionsGroup(_AvailabilityCheckable, _Negatable):

    def __init__(self, groupType, isNegative=False):
        super(_ConditionsGroup, self).__init__()
        self.items = []
        self.type = groupType
        self.isNegative = isNegative

    def getName(self):
        return self.type

    def isAvailable(self, *args, **kwargs):
        res = self._isAvailable(*args, **kwargs)
        if self.isNegative:
            res = not res
        return res

    def add(self, condition):
        if isinstance(condition, list) or isinstance(condition, tuple):
            for cond in condition:
                self._addNewCondition(cond)

        else:
            self._addNewCondition(condition)

    def remove(self, condition):
        self.items.remove(condition)

    def find(self, condName):
        for cond in self.items:
            if cond.getName() == condName:
                return cond

        return None

    def findAll(self, condName):
        result = []
        for cond in self.items:
            if cond.getName() == condName:
                result.append(cond)

        return result

    def negate(self):
        self.isNegative = not self.isNegative

    def isEmpty(self):
        return not len(self.items)

    def format(self, svrEvents):
        subBlocks = self._formatSubBlocks(svrEvents)
        if len(subBlocks) > 1:
            return [formatters.packContainer(subBlocks=subBlocks)]
        return subBlocks if len(subBlocks) > 0 else []

    def getSortedItems(self):
        return sorted(self.items, cmp=self._sortItems, key=operator.methodcaller('getName'))

    @classmethod
    def _sortItems(cls, a, b):
        if a not in _SORT_ORDER:
            return 1
        return -1 if b not in _SORT_ORDER else _SORT_ORDER_INDICES[a] - _SORT_ORDER_INDICES[b]

    def _addNewCondition(self, cond):
        if isinstance(cond, _Updatable):
            otherCond = self.find(cond.getName())
            if otherCond is None:
                self.items = [ c for c in self.items if not cond.update(c, self.type) ]
            elif otherCond.update(cond, self.type):
                cond = None
        if cond is not None:
            self.items.append(cond)
        return

    def _formatSubBlocks(self, svrEvents):
        return []

    def __repr__(self):
        return '%s<count=%d>' % (self.__class__.__name__, len(self.items))


class _Requirement(_Condition, _AvailabilityCheckable, _Negatable):

    def __repr__(self):
        return '%s<>' % self.__class__.__name__


class _VehicleRequirement(_Requirement):

    def _isAvailable(self, vehicle):
        return True


class _VehsListParser(object):

    def __init__(self):
        self.__vehsCache = None
        return

    def _clearItemsCache(self):
        self.__vehsCache = None
        return

    def _preProcessCriteria(self, criteria):
        return criteria

    def _isAnyVehicleAcceptable(self, data):
        return not len(set(data.keys()) & {'types',
         'nations',
         'levels',
         'classes'})

    def _getFilterCriteria(self, data):
        criteria = ~REQ_CRITERIA.SECRET
        fTypes, fNations, fLevels, fClasses = self._parseFilters(data)
        if fTypes is not None:
            criteria |= REQ_CRITERIA.VEHICLE.SPECIFIC_BY_CD(fTypes)
        else:
            if fNations is not None:
                criteria |= REQ_CRITERIA.NATIONS(fNations)
            if fLevels is not None:
                criteria |= REQ_CRITERIA.VEHICLE.LEVELS(fLevels)
            if fClasses is not None:
                criteria |= REQ_CRITERIA.VEHICLE.CLASSES(fClasses)
        return self._preProcessCriteria(criteria)

    def _getVehiclesList(self, data):
        if self.__vehsCache is None:
            self.__vehsCache = sorted(g_itemsCache.items.getVehicles(self._getFilterCriteria(data)).itervalues())
        return self.__vehsCache

    def _parseFilters(self, data):
        types, nationsList, levels, classes = (None, None, None, None)
        if 'types' in data:
            types = _getNodeValue(data, 'types')
        if 'nations' in data:
            nationsList = _getNodeValue(data, 'nations')
        if 'levels' in data:
            levels = _getNodeValue(data, 'levels')
        if 'classes' in data:
            acceptedClasses = _getNodeValue(data, 'classes')
            classes = [ name for name, index in constants.VEHICLE_CLASS_INDICES.items() if index in acceptedClasses ]
        return (types,
         nationsList,
         levels,
         classes)


class _VehsListCondition(_Condition, _VehsListParser):

    def __init__(self, name, data):
        super(_VehsListCondition, self).__init__(name, dict(data))
        self._relation = _findRelation(self._data.keys())
        self._relationValue = _getNodeValue(self._data, self._relation)
        self._isNegative = False

    def negate(self):
        if self._relation is not None:
            self._relation = RELATIONS.getOppositeRelation(self._relation)
        else:
            self._isNegative = not self._isNegative
        self._isNegative = False
        return

    def clearItemsCache(self):
        self._clearItemsCache()

    def _formatVehsTable(self):
        return []

    def _getLabelKey(self):
        pass

    def _formatData(self, svrEvents, current=None, total=None):
        relation, value = (None, None)
        labelKey = self._getLabelKey()
        isCumulative = current is not None and total is not None
        if self._isAnyVehicleAcceptable(self._data):
            if not isCumulative:
                subBlocks = [formatters.packTextBlock(i18n.makeString('%s/all' % labelKey))]
            else:
                subBlocks = [formatters.packTextCondition(i18n.makeString('%s/all' % labelKey), current=current, total=total)]
        elif 'types' not in self._data:
            _, fNations, fLevels, fClasses = self._parseFilters(self._data)
            keys, kwargs = [], {}
            if fNations:
                keys.append('nation')
                kwargs['nation'] = ', '.join((i18n.makeString('#menu:nations/%s' % nations.NAMES[idx]) for idx in fNations))
            if fClasses:
                keys.append('type')
                kwargs['type'] = ', '.join([ i18n.makeString('#menu:classes/%s' % name) for name in fClasses ])
            if fLevels:
                keys.append('level')
                kwargs['level'] = ', '.join([ int2roman(lvl) for lvl in fLevels ])
            if not isCumulative:
                subBlocks = [formatters.packTextBlock(i18n.makeString(('%s/%s' % (labelKey, '_'.join(keys))), **kwargs), value=self._relationValue, relation=self._relation)]
            else:
                subBlocks = [formatters.packTextCondition(i18n.makeString(('%s/%s' % (labelKey, '_'.join(keys))), **kwargs), current=current, total=total)]
        else:
            relation, value = self._relation, self._relationValue
            subBlocks = [self._formatVehsTable()]
        return formatters.packContainer(i18n.makeString(labelKey), isResizable=True, isOpened=True, subBlocks=subBlocks, value=value, relation=relation, current=current, total=total)

    def _format(self, svrEvents):
        return [self._formatData(svrEvents)]

    def _preProcessCriteria(self, criteria):
        return ~criteria if self._isNegative else criteria


class _VehsListRequirement(_VehsListCondition, _AvailabilityCheckable, _Negatable):

    def _isAvailable(self):
        vehsList = self._getVehiclesList(self._data)
        if self._relation is not None:
            return _handleRelation(self._relation, len(filter(self._checkVehicle, vehsList)), self._relationValue)
        else:
            for v in vehsList:
                if not self._checkVehicle(v):
                    return False

            return True

    def _checkVehicle(self, vehicle):
        return True

    def __repr__(self):
        return '%s<%s=%r>' % (self.__class__.__name__, self._relation, self._relationValue)


class AndGroup(_ConditionsGroup):

    def __init__(self, isNegative=False):
        super(AndGroup, self).__init__(GROUP_TYPE.AND, isNegative)

    def _formatSubBlocks(self, svrEvents):
        subBlocks = []
        for cond in self.getSortedItems():
            subBlocks.extend(cond.format(svrEvents))

        return subBlocks

    def _isAvailable(self, *args, **kwargs):
        res = True
        for cond in self.items:
            res = cond.isAvailable(*args, **kwargs)
            if not res:
                return res

        return res


class OrGroup(_ConditionsGroup):

    def __init__(self, isNegative=False):
        super(OrGroup, self).__init__(GROUP_TYPE.OR, isNegative)

    def _formatSubBlocks(self, svrEvents):
        subBlocks = []
        for cond in self.getSortedItems():
            subBlocks.extend(cond.format(svrEvents))

        result = []
        for idx, block in enumerate(subBlocks):
            result.append(block)
            if idx < len(subBlocks) - 1:
                result.append(formatters.packSeparator(makeHtmlString('html_templates:lobby/quests', 'or'), needAlign=True))

        return result

    def _isAvailable(self, *args, **kwargs):
        for cond in self.items:
            if cond.isAvailable(*args, **kwargs):
                return True

        return False


class IGR(_Requirement, _Updatable):

    def __init__(self, data):
        super(IGR, self).__init__('igrType', dict(data))
        self._igrTypes = {self._data.get('value')}

    def negate(self):
        igrTypes = constants.IGR_TYPE
        self._igrTypes ^= {igrTypes.BASE, igrTypes.PREMIUM}

    def update(self, other, groupType):
        if groupType == GROUP_TYPE.OR:
            if other.getName() == 'igrType':
                self._igrTypes |= other._igrTypes
                return True
        return False

    def _isAvailable(self):
        from gui import game_control
        return game_control.g_instance.igr.getRoomType() in self._igrTypes

    def _format(self, svrEvents):
        label = None
        igrTypes = constants.IGR_TYPE
        if self._igrTypes.issuperset({igrTypes.BASE, igrTypes.PREMIUM}):
            label = '#quests:details/requirements/igr'
        elif self._igrTypes & {igrTypes.BASE}:
            label = '#quests:details/requirements/igrBasic'
        elif self._igrTypes & {igrTypes.PREMIUM}:
            label = '#quests:details/requirements/igrPremium'
        return [formatters.packTextBlock(makeHtmlString('html_templates:lobby/quests', 'playInIgr', {'label': i18n.makeString(label)}), isDone=self.isAvailable())] if label is not None else None

    def __repr__(self):
        return 'IGR<types=%s>' % self._igrTypes


class GlobalRating(_Requirement):

    def __init__(self, data):
        super(GlobalRating, self).__init__('GR', dict(data))
        self._relation = _findRelation(self._data.keys())
        self._relationValue = float(_getNodeValue(self._data, self._relation))

    def negate(self):
        self._relation = RELATIONS.getOppositeRelation(self._relation)

    def _isAvailable(self):
        return False if self._relationValue is None else _handleRelation(self._relation, g_itemsCache.items.stats.getGlobalRating(), self._relationValue)

    def _format(self, svrEvents):
        return [formatters.packTextBlock(i18n.makeString('#quests:details/requirements/globalRating'), value=self._relationValue, relation=self._relation, isDone=self.isAvailable())]

    def __repr__(self):
        return 'GlobalRating<%s=%s>' % (self._relation, str(self._relationValue))


class PremiumAccount(_Requirement):

    def __init__(self, data):
        super(PremiumAccount, self).__init__('premiumAccount', dict(data))
        self._needValue = self._data.get('value')

    def negate(self):
        self._needValue = not self._needValue

    def _isAvailable(self):
        if self._needValue is not None:
            isPremium = account_helpers.isPremiumAccount(g_itemsCache.items.stats.attributes)
            return isPremium == self._needValue
        else:
            return True

    def _format(self, svrEvents):
        if self._needValue:
            label = i18n.makeString('#quests:details/requirements/premiumAccount')
        else:
            label = i18n.makeString('#quests:details/requirements/notPremiumAccount')
        return [formatters.packTextBlock(label, isDone=self.isAvailable())]

    def __repr__(self):
        return 'PremiumAccount<value=%r>' % self._needValue


class InClan(_Requirement):

    def __init__(self, data):
        super(InClan, self).__init__('inClan', dict(data))
        self._ids = _getNodeValue(self._data, 'ids')
        self._isNegative = False

    def negate(self):
        self._isNegative = not self._isNegative

    def _isAvailable(self):
        clanDBID = g_itemsCache.items.stats.clanDBID
        if self._ids is not None:
            if not self._isNegative:
                return clanDBID in self._ids
            else:
                return clanDBID not in self._ids
        return bool(clanDBID) != self._isNegative

    def _format(self, svrEvents):
        labelKey = None
        result = []
        if self._ids is None:
            labelKey = 'notInAnyClan' if self._isNegative else 'inAnyClan'
        else:
            clanDBID = g_itemsCache.items.stats.clanDBID
            if not self._isNegative:
                if clanDBID:
                    labelKey = 'forCurrentClan' if clanDBID in self._ids else 'notForCurrentClan'
                else:
                    labelKey = 'inClan'
            elif clanDBID and clanDBID in self._ids:
                labelKey = 'notForCurrentClan'
        if labelKey is not None:
            result.append(formatters.packTextBlock(i18n.makeString('#quests:details/requirements/%s' % labelKey), isDone=self.isAvailable()))
        return result

    def __repr__(self):
        return 'InClan<value=%r>' % self._ids


class Token(_Requirement):

    def __init__(self, data):
        super(Token, self).__init__('token', dict(data))
        self._id = _getNodeValue(self._data, 'id')
        self._consumable = 'consumable' in self._data
        self._relation = _findRelation(self._data.keys())
        self._relationValue = int(_getNodeValue(self._data, self._relation, 0))

    def negate(self):
        self._relation = RELATIONS.getOppositeRelation(self._relation)

    def _isAvailable(self):
        from gui.shared import g_eventsCache
        tokenCount = g_eventsCache.questsProgress.getTokenCount(self._id)
        return _handleRelation(self._relation, tokenCount, self._relationValue)

    def _format(self, svrEvents):
        result = []
        for eID, e in svrEvents.iteritems():
            if e.getType() in (constants.EVENT_TYPE.BATTLE_QUEST, constants.EVENT_TYPE.TOKEN_QUEST):
                children = e.getChildren()
                if self._id in children:
                    for qID in children[self._id]:
                        quest = svrEvents.get(qID)
                        if quest is not None:
                            result.append(formatters.packTextBlock(i18n.makeString('#quests:details/requirements/token', quest.getUserName()), questID=qID, isDone=self.isAvailable()))
                        else:
                            LOG_WARNING('Unknown quest id in token conditions', qID)

        return result

    def __repr__(self):
        return 'Token<id=%s; %s=%d; consumable=%r>' % (self._id,
         self._relation,
         self._relationValue,
         self._consumable)


class VehiclesUnlocked(_VehsListRequirement):

    def __init__(self, data):
        super(VehiclesUnlocked, self).__init__('vehiclesUnlocked', dict(data))

    def _checkVehicle(self, vehicle):
        return vehicle.isUnlocked

    def _getLabelKey(self):
        pass

    def _formatVehsTable(self):
        return formatters.packVehiclesBlock(formatters.VEH_UNLOCKS_HEADER, disableChecker=lambda v: not v.isUnlocked, vehs=_prepareVehData(self._getVehiclesList(self._data)))


class VehiclesOwned(_VehsListRequirement):

    def __init__(self, data):
        super(VehiclesOwned, self).__init__('vehiclesOwned', dict(data))

    def _checkVehicle(self, vehicle):
        return vehicle.isInInventory

    def _getLabelKey(self):
        pass

    def _formatVehsTable(self):
        return formatters.packVehiclesBlock(formatters.VEH_OWNED_HEADER, disableChecker=lambda v: not v.isInInventory, vehs=_prepareVehData(self._getVehiclesList(self._data)), showInHangarCB=True, isShowInHangarCBChecked=False)


class PremiumVehicle(_VehicleRequirement):

    def __init__(self, data):
        super(PremiumVehicle, self).__init__('premiumVehicle', dict(data))
        self._needValue = self._data.get('value')

    def negate(self):
        self._needValue = not self._needValue

    def _isAvailable(self, vehicle):
        return vehicle.isPremium == self._needValue

    def __repr__(self):
        return 'PremiumVehicle<value=%r>' % self._needValue


class XPMultipliedVehicle(_VehicleRequirement):

    def __init__(self, data):
        super(XPMultipliedVehicle, self).__init__('hasReceivedMultipliedXP', dict(data))
        self._needValue = self._data.get('value')

    def negate(self):
        self._needValue = not self._needValue

    def _format(self, svrEvents):
        if self._needValue:
            key = '#quests:details/requirements/vehicle/receivedMultXp'
        else:
            key = '#quests:details/requirements/vehicle/notReceivedMultXp'
        return [formatters.packTextBlock(i18n.makeString(key, mult=g_itemsCache.items.shop.dailyXPFactor))]

    def _isAvailable(self, vehicle):
        return (vehicle.dailyXPFactor == -1) == self._needValue

    def __repr__(self):
        return 'XPMultipliedVehicle<value=%r>' % self._needValue


class VehicleDescr(_VehicleRequirement, _VehsListParser, _Updatable):

    def __init__(self, data, vehReqs):
        super(VehicleDescr, self).__init__('vehicleDescr', dict(data))
        self._otherCriteria = REQ_CRITERIA.EMPTY
        self._isNegative = False
        self._isMultXpReceived = None
        self._isPremium = None
        self._vehReqs = weakref.proxy(vehReqs)
        return

    def clearItemsCache(self):
        self._clearItemsCache()

    def negate(self):
        self._isNegative = not self._isNegative

    def isAnyVehicleAcceptable(self):
        return self._isAnyVehicleAcceptable(self._data)

    def update(self, other, groupType):
        if groupType != GROUP_TYPE.AND:
            return False
        if other.getName() == 'vehicleDescr':
            self._otherCriteria |= other._getFilterCriteria(other._data)
            return True
        if other.getName() == 'hasReceivedMultipliedXP':
            self._isMultXpReceived = other._needValue
        elif other.getName() == 'premiumVehicle':
            self._isPremium = other._needValue
        return False

    def getVehiclesList(self):
        return self._getVehiclesList(self._data)

    def _preProcessCriteria(self, criteria):
        if self._isPremium is not None:
            if self._isPremium:
                criteria |= REQ_CRITERIA.VEHICLE.PREMIUM
            else:
                criteria |= ~REQ_CRITERIA.VEHICLE.PREMIUM
        return ~criteria if self._isNegative else criteria | self._otherCriteria

    def _isAvailable(self, vehicle):
        return vehicle in self._getVehiclesList(self._data)

    def _format(self, svrEvents):
        predicate = None
        if self._vehReqs is not None:
            predicate = self._vehReqs.isAvailable
        return [formatters.packVehiclesBlock(formatters.VEH_REQUIRED_HEADER, disableChecker=lambda v: not v.isInInventory, vehs=_prepareVehData(self._getVehiclesList(self._data), predicate), showInHangarCB=True, isShowInHangarCBChecked=True)]


class _DossierValue(_Requirement):

    def __init__(self, name, data):
        super(_DossierValue, self).__init__(name, dict(data))
        self._recordName = _getNodeValue(self._data, 'record', '').split(':')
        self._average = 'average' in self._data
        self._relation = _findRelation(self._data.keys())
        self._relationValue = float(_getNodeValue(self._data, self._relation, 0.0))

    def negate(self):
        self._relation = RELATIONS.getOppositeRelation(self._relation)

    def _checkDossier(self, dossier):
        block, record = self._recordName
        dossierDescr = dossier.getDossierDescr()
        dossierValue = dossierDescr[block][record]
        if self._average:
            battlesCount = dossier.getTotalStats().getBattlesCount()
            dossierValue /= float(battlesCount or 1)
        return _handleRelation(self._relation, dossierValue, self._relationValue)

    def _getFmtLabel(self):
        if not self._average:
            fmtKey = '#quests:details/requirements/dossierValue'
        else:
            fmtKey = '#quests:details/requirements/dossierAvgValue'
        return i18n.makeString(fmtKey, self.__getLabelKey())

    def __getLabelKey(self):
        block, record = self._recordName
        if block in ('company', 'company2'):
            key = '#quests:details/dossier/company/%s' % record
        elif block in ('clan', 'clan2'):
            key = '#quests:details/dossier/clan/%s' % record
        else:
            key = '#quests:details/dossier/%s' % record
        return i18n.makeString(key)

    def __repr__(self):
        return '%s<record=%s; average=%r; %s=%.2f>' % (self.__class__.__name__,
         self._recordName,
         self._average,
         self._relation,
         self._relationValue)


class AccountDossierValue(_DossierValue):

    def __init__(self, data):
        super(AccountDossierValue, self).__init__('accountDossier', dict(data))

    def _isAvailable(self):
        return self._checkDossier(g_itemsCache.items.getAccountDossier())

    def _format(self, svrEvents):
        return [formatters.packTextBlock(self._getFmtLabel(), value=self._relationValue, relation=self._relation, isDone=self.isAvailable())]


class VehicleDossierValue(_DossierValue):

    def __init__(self, data):
        super(VehicleDossierValue, self).__init__('vehicleDossier', dict(data))

    def _isAvailable(self, vehicle):
        return self._checkDossier(g_itemsCache.items.getVehicleDossier(vehicle.intCD))

    def _format(self, svrEvents):
        return [formatters.packTextBlock(self._getFmtLabel(), value=self._relationValue, relation=self._relation)]


class BattleBonusType(_Condition, _Negatable):

    def __init__(self, data):
        super(BattleBonusType, self).__init__('bonusTypes', dict(data))
        self._types = self._data.get('value')

    def negate(self):
        newTypes = []
        for bt in constants.ARENA_BONUS_TYPE.RANGE:
            if bt not in self._types:
                newTypes.append(bt)

        self._types = newTypes

    def _format(self, svrEvents):
        return [formatters.packIconTextBlock(formatters.formatGray('#quests:details/conditions/battleBonusType'), iconTexts=[ formatters.packBonusTypeElement(bt) for bt in self._types ])]

    def __repr__(self):
        return 'BonusType<types=%r>' % self._types


class BattleSquad(_Condition, _Negatable):

    def __init__(self, data):
        super(BattleSquad, self).__init__('isSquad', dict(data))
        self._isSquad = self._data.get('value')

    def negate(self):
        self._isSquad = not self._isSquad

    def _format(self, svrEvents):
        result = []
        if self._isSquad:
            result.append(formatters.packIconTextBlock(formatters.formatGray('#quests:details/conditions/formation'), iconTexts=[formatters.packFormationElement('squad')]))
        else:
            result.append(formatters.packTextBlock('#quests:details/conditions/notSquad'))
        return result

    def __repr__(self):
        return 'BattleSquad<isSquad=%r>' % self._isSquad


class BattleCamouflage(_Condition, _Negatable):

    def __init__(self, data):
        super(BattleCamouflage, self).__init__('camouflageKind', dict(data))
        self._camos = self._data.get('value')

    def negate(self):
        newCamos = []
        for camoTypeName, camoID in vehicles.CAMOUFLAGE_KINDS.iteritems():
            if camoID not in self._camos:
                newCamos.append(camoID)

        self._camos = newCamos

    def _format(self, svrEvents):
        camos = []
        for camoTypeName, camoID in vehicles.CAMOUFLAGE_KINDS.iteritems():
            if camoID in self._camos:
                camos.append(formatters.packCamoElement(camoTypeName))

        return [formatters.packIconTextBlock(formatters.formatGray('#quests:details/conditions/mapsType'), iconTexts=camos)] if len(camos) else []

    def __repr__(self):
        return 'BattleCamouflage<camos=%r>' % self._camos


class BattleMap(_Condition, _Negatable):

    def __init__(self, data):
        super(BattleMap, self).__init__('geometryNames', dict(data))
        self._maps = self._data.get('value')
        self._isNegative = False

    def negate(self):
        self._isNegative = not self._isNegative

    def _format(self, svrEvents):
        maps = []
        for atID in self._maps:
            fmt = formatters.packMapElement(atID)
            if fmt is not None:
                maps.append(fmt)

        key = 'maps' if len(maps) > 1 else 'map'
        return [formatters.packIconTextBlock(formatters.formatGray('#quests:details/conditions/%s' % key), iconTexts=sorted(maps, key=operator.methodcaller('getLabel')))]

    def __repr__(self):
        return 'BattleMap<maps=%r>' % self._maps


class Win(_Condition, _Negatable):

    def __init__(self, data):
        super(Win, self).__init__('win', dict(data))
        self._isWin = self._data.get('value')

    def negate(self):
        self._isWin = not self._isWin

    def _format(self, svrEvents):
        key = 'win' if self._isWin else 'notWin'
        return [formatters.packTextBlock(i18n.makeString('#quests:details/conditions/%s' % key))]

    def __repr__(self):
        return 'Win<value=%r>' % self._isWin


class Survive(_Condition, _Negatable):

    def __init__(self, data):
        super(Survive, self).__init__('isAlive', dict(data))
        self._isAlive = self._data.get('value')

    def negate(self):
        self._isAlive = not self._isAlive

    def _format(self, svrEvents):
        key = 'survive' if self._isAlive else 'notSurvive'
        return [formatters.packTextBlock(i18n.makeString('#quests:details/conditions/%s' % key))]

    def __repr__(self):
        return 'Survive<value=%r>' % self._isAlive


class Achievements(_Condition, _Negatable, _Updatable):

    def __init__(self, data):
        super(Achievements, self).__init__('achievements', dict(data))
        self._achieves = set(self._data.get('value'))
        self._isNegative = False

    def negate(self):
        self._isNegative = not self._isNegative

    def update(self, other, groupType):
        if groupType == GROUP_TYPE.OR and other.getName() == 'achievements':
            self._achieves |= other._achieves
            return True
        return False

    def _format(self, svrEvents):
        return [formatters.packIconTextBlock(formatters.formatBright('#quests:details/conditions/achievements'), iconTexts=[ formatters.packAchieveElement(idx) for idx in self._achieves ])]

    def __repr__(self):
        return 'Achievements<idx=%r>' % self._achieves


class ClanKills(_Condition, _Negatable):
    pass


class _Cumulativable(_Condition):
    __metaclass__ = ABCMeta

    def getProgressPerGroup(self, curProgData=None, prevProgData=None):
        return self._parseProgress(curProgData, prevProgData)

    def formatByGroup(self, svrEvents, groupByKey):
        return self._formatByGroup(svrEvents, groupByKey)

    def getUserString(self):
        pass

    def _formatByGroup(self, svrEvents, groupByKey):
        return []

    @abstractmethod
    def _getKey(self):
        pass

    @abstractmethod
    def _getTotalValue(self):
        pass

    @abstractmethod
    def _getBonusData(self):
        pass

    def _parseProgress(self, curProgData, prevProgData):
        result = {}
        bonus = self._getBonusData()
        curProgData = bonus.getProgress() if curProgData is None else curProgData
        if bonus is None:
            return result
        else:
            key = self._getKey()
            total = self._getTotalValue()
            groupBy = bonus.getGroupByValue()
            if groupBy is None:
                diff = 0
                curProg = curProgData.get(None, {})
                current = min(curProg.get(key, 0), total)
                if prevProgData is not None:
                    prevProg = prevProgData.get(None, {})
                    diff = current - min(prevProg.get(key, 0), total)
                else:
                    result[None] = (min(curProg.get(key, 0), total),
                     total,
                     diff,
                     self.__isProgressCompleted(curProg))
            else:
                for gByKey, progress in curProgData.iteritems():
                    diff = 0
                    current = min(progress.get(key, 0), total)
                    if prevProgData is not None:
                        prevProg = prevProgData.get(gByKey, {})
                        diff = current - min(prevProg.get(key, 0), total)
                    else:
                        result[gByKey] = (current,
                         total,
                         diff,
                         self.__isProgressCompleted(progress))

            return result

    def __getProgDiff(self, curProg, prevProg):
        if prevProg is None:
            return 0
        else:
            key = self._getKey()
            return curProg.get(key, 0) - prevProg.get(key, 0)

    def __isProgressCompleted(self, progress):
        bonusLimit = self._getBonusData().getBonusLimit()
        return progress.get('bonusCount', 0) >= self._getBonusData().getBonusLimit() if bonusLimit is not None else False


class BattlesCount(_Cumulativable):

    def __init__(self, data, bonusCond):
        super(BattlesCount, self).__init__('battles', dict(data))
        self._bonus = weakref.proxy(bonusCond)

    def getUserString(self):
        return i18n.makeString('#quests:details/dossier/battlesCount')

    def _getKey(self):
        pass

    def _getTotalValue(self):
        return self._data.get('value', 0)

    def _getBonusData(self):
        return self._bonus

    def __repr__(self):
        return 'BattlesCount<key=%s; total=%d>' % (self._getKey(), self._getTotalValue())


class BattleResults(_Condition, _Negatable):

    def __init__(self, data, localeKey='single'):
        super(BattleResults, self).__init__('results', dict(data))
        self._keyName = _getNodeValue(self._data, 'key')
        self._max = int(_getNodeValue(self._data, 'max', 0))
        self._isTotal = 'total' in self._data
        self._isAvg = 'average' in self._data
        self._relation = _findRelation(self._data.keys())
        self._relationValue = _getNodeValue(self._data, self._relation)
        self._localeKey = localeKey

    def negate(self):
        self._relation = RELATIONS.getOppositeRelation(self._relation)

    def format(self, svrEvents):
        key = i18n.makeString('#quests:details/conditions/cumulative/%s' % self._keyName)
        if self._max:
            label = i18n.makeString('#quests:details/conditions/results/%s/%s' % (self._localeKey, 'bothTeams' if self._isTotal else 'halfTeam'), param=key, count=self._max)
        elif self._isAvg:
            label = i18n.makeString('#quests:details/conditions/results/%s/avg' % self._localeKey, param=key)
        else:
            label = i18n.makeString('#quests:details/conditions/results/%s/simple' % self._localeKey, param=key)
        return [formatters.packTextBlock(label, value=self._relationValue, relation=self._relation)]

    def __repr__(self):
        return 'BattleResults<key=%s; %s=%r; max=%d; total=%r; avg=%r>' % (self._keyName,
         self._relation,
         self._relationValue,
         self._max,
         self._isTotal,
         self._isAvg)


class UnitResults(_Condition, _Negatable):

    def __init__(self, data):
        super(UnitResults, self).__init__('unitResults', dict(data))
        self._isAllAlive = _getNodeValue(self._data, 'allAlive', False)
        self._isNegative = False
        self._results = []
        for keyName, value in data:
            if keyName == 'results':
                self._results.append(BattleResults(value, localeKey='unit'))

    def negate(self):
        self._isNegative = not self._isNegative

    def _format(self, svrEvents):
        results = []
        if self._isAllAlive:
            results.append(formatters.packTextBlock(i18n.makeString('#quests:details/conditions/results/unit/alive')))
        for r in self._results:
            results.extend(r.format(svrEvents))

        return results

    def __repr__(self):
        return 'UnitResults<resultsCount=%d>' % len(self._results)


class CumulativeResult(_Cumulativable):

    def __init__(self, data, bonusCond, isUnit=False):
        super(CumulativeResult, self).__init__('cumulative', dict(data))
        self._bonus = weakref.proxy(bonusCond)
        self._key, self._total = self._data.get('value', (None, 0))
        self._isUnit = isUnit
        return None

    def getUserString(self):
        return self.__getLabelString()

    def _getKey(self):
        return 'unit_%s' % self._key if self._isUnit else self._key

    def _getTotalValue(self):
        return self._total

    def _getBonusData(self):
        return self._bonus

    def _format(self, svrEvents):
        return [formatters.packTextCondition(self.__getLabelString(), value=self._total)]

    def _formatByGroup(self, svrEvents, groupByKey):
        progress = self.getProgressPerGroup()
        if groupByKey in progress:
            current, total, _, _ = progress[groupByKey]
            return [formatters.packTextCondition(self.__getLabelString(), current=current, total=total)]
        return []

    def __getLabelString(self):
        param = i18n.makeString('#quests:details/conditions/cumulative/%s' % self._key)
        if self._isUnit:
            label = '#quests:details/conditions/cumulative/unit'
        else:
            label = '#quests:details/conditions/cumulative/single'
        return i18n.makeString(label, param=param)

    def __repr__(self):
        return 'CumulativeResult<key=%s; total=%d>' % (self._getKey(), self._getTotalValue())


class VehicleKills(_VehsListCondition):

    def __init__(self, data):
        super(VehicleKills, self).__init__('vehicleKills', dict(data))

    def _getLabelKey(self):
        pass

    def _formatVehsTable(self):
        return formatters.packVehiclesBlock(formatters.VEH_KILLS_HEADER, vehs=_prepareVehData(self._getVehiclesList(self._data)))

    def __repr__(self):
        return 'VehicleKills<%s=%d>' % (self._relation, self._relationValue)


class VehicleKillsCumulative(_Cumulativable, VehicleKills):

    def __init__(self, data, bonusCond):
        super(VehicleKills, self).__init__('vehicleKillsCumulative', dict(data))
        self._bonus = weakref.proxy(bonusCond)

    def getUserString(self):
        return i18n.makeString(self._getLabelKey())

    def _getKey(self):
        pass

    def _getTotalValue(self):
        return self._relationValue

    def _getBonusData(self):
        return self._bonus

    def _formatByGroup(self, svrEvents, groupByKey):
        if self._bonus is not None:
            progress = self.getProgressPerGroup()
            if groupByKey in progress:
                current, total, _, _ = progress[groupByKey]
                if self._bonus.getGroupByValue() is not None:
                    return [formatters.packTextCondition(i18n.makeString(self._getLabelKey()), relation=self._relation, value=self._relationValue, current=current, total=total)]
                else:
                    return [self._formatData(svrEvents, current, total)]
        return []

    def __repr__(self):
        return 'VehicleKills<key=%s; %s=%d; total=%d>' % (self._getKey(),
         self._relation,
         self._relationValue,
         self._getTotalValue())