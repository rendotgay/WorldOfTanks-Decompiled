# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/server_events/events_helpers.py
# Compiled at: 2014-01-28 07:43:17
import time
import operator
from collections import defaultdict
import BigWorld
import constants
from account_helpers.AccountSettings import AccountSettings
from helpers import i18n, int2roman
from debug_utils import LOG_DEBUG
from gui import makeHtmlString, game_control
from gui.shared import events, g_eventBus, g_itemsCache
from gui.shared.utils import CONST_CONTAINER
from gui.shared.server_events import formatters
from gui.shared.server_events.modifiers import ACTION_MODIFIER_TYPE
from gui.shared.server_events2 import conditions
from gui.Scaleform.locale.QUESTS import QUESTS
_ONE_HOUR = 3600
_ONE_DAY = 24 * _ONE_HOUR
_HALF_YEAR = 183 * _ONE_DAY
FINISH_TIME_LEFT_TO_SHOW = _ONE_DAY
START_TIME_LIMIT = 5 * _ONE_DAY

class _EventInfo(object):

    class EVENT_STATUS(CONST_CONTAINER):
        COMPLETED = 'done'
        NOT_AVAILABLE = 'notAvailable'
        NONE = ''

    NO_BONUS_COUNT = -1

    def __init__(self, event):
        self.event = event

    def getInfo(self, svrEvents, pPrev=None, pCur=None, noProgressInfo=False):
        if noProgressInfo:
            status, statusMsg = self.EVENT_STATUS.NONE, self._getStatus()[1]
            bonusCount = self.NO_BONUS_COUNT
            qProgCur, qProgbarType, tooltip = 0, formatters.PROGRESS_BAR_TYPE.NONE, None
        else:
            bonusCount = self._getBonusCount()
            status, statusMsg = self._getStatus()
            qProgCur, qProgbarType, tooltip = self._getProgressValues(svrEvents, pPrev, pCur)
        return {'questID': self.event.getID(),
         'isNew': isNewEvent(self.event, AccountSettings.getSettings('quests')),
         'eventType': self.event.getType(),
         'status': status,
         'IGR': self.event.isIGR(),
         'taskType': self.event.getUserType(),
         'description': self.event.getUserName(),
         'timerDescr': self._getTimerMsg(),
         'tasksCount': bonusCount,
         'progrBarType': qProgbarType,
         'progrTooltip': tooltip,
         'maxProgrVal': 100,
         'currentProgrVal': qProgCur,
         'isLock': False,
         'isLocked': False}

    def getDetails(self, svrEvents):
        dateString = None
        if self.event.getStartTimeLeft() > 0:
            dateString = i18n.makeString(QUESTS.DETAILS_HEADER_ACTIVEDURATION, startTime=self._getDateTimeString(self.event.getStartTime()), finishTime=self._getDateTimeString(self.event.getFinishTime()))
        elif self.event.getFinishTimeLeft() <= _HALF_YEAR:
            dateString = i18n.makeString(QUESTS.DETAILS_HEADER_TILLDATE, finishTime=self._getDateTimeString(self.event.getFinishTime()))
        eProgCur, eProgbarType, tooltip = self._getProgressValues(svrEvents)
        subTasks, nextTasks = self._getSubQuests(svrEvents)
        status, statusMsg = self._getStatus()
        return {'header': {'title': self.event.getUserName(),
                    'date': dateString,
                    'status': status,
                    'statusDescription': statusMsg,
                    'progrBarType': eProgbarType,
                    'eventType': self.event.getType(),
                    'progrTooltip': tooltip,
                    'maxProgrVal': 100,
                    'currentProgrVal': eProgCur,
                    'tasksCount': self._getBonusCount()},
         'info': {'descr': self._getDescription(),
                  'subtasks': subTasks,
                  'conditions': self._getConditionsOld()},
         'award': self._getBonuses(svrEvents),
         'nextTasks': nextTasks}

    def getDetails2(self, svrEvents):
        eProgCur, eProgbarType, tooltip = self._getProgressValues(svrEvents)
        status, statusMsg = self._getStatus()
        return {'header': {'title': self.event.getUserName(),
                    'date': self._getActiveDateTimeString(),
                    'status': status,
                    'statusDescription': statusMsg,
                    'progrBarType': eProgbarType,
                    'eventType': self.event.getType(),
                    'progrTooltip': tooltip,
                    'maxProgrVal': 100,
                    'currentProgrVal': eProgCur,
                    'tasksCount': self._getBonusCount()},
         'award': self._getBonuses(svrEvents),
         'requirements': {'title': '',
                          'description': '',
                          'containerElements': self._getRequirements(svrEvents)},
         'conditions': {'title': self._getConditionsTitle(),
                        'description': self._getConditionsDescription(),
                        'topConditions': self._getTopConditions(svrEvents),
                        'containerElements': self._getConditions(svrEvents)}}

    def getPostBattleInfo(self, svrEvents, pCur, pPrev, isProgressReset, isCompleted):
        index = 0
        progresses = []
        if not isProgressReset and not isCompleted:
            bonusCond = self.event.bonusCond.getConditions()
            if bonusCond is not None:
                for cond in bonusCond.items:
                    if isinstance(cond, conditions._Cumulativable):
                        for groupByKey, (curProg, totalProg, diff, _) in cond.getProgressPerGroup(pCur, pPrev).iteritems():
                            label = cond.getUserString()
                            if not diff or not label:
                                continue
                            index += 1
                            progresses.append({'progrTooltip': None,
                             'progrBarType': formatters.PROGRESS_BAR_TYPE.SIMPLE,
                             'maxProgrVal': totalProg,
                             'currentProgrVal': curProg,
                             'description': '%d. %s' % (index, label),
                             'progressDiff': '+ %s' % diff})

            if not len(progresses):
                return
        alertMsg = ''
        if isProgressReset:
            alertMsg = i18n.makeString('#quests:postBattle/progressReset')
        diffStr, awards = ('', None)
        if not isProgressReset and isCompleted:
            awards = self._getBonuses(svrEvents)
        return {'title': self.event.getUserName(),
         'awards': awards,
         'progressList': progresses,
         'alertMsg': alertMsg,
         'questInfo': self.getInfo(svrEvents, pCur, pPrev)}

    @classmethod
    def _getTillTimeString(cls, timeValue):
        gmtime = time.gmtime(timeValue)
        if START_TIME_LIMIT >= timeValue > _ONE_DAY:
            days = int(time.struct_time(gmtime).tm_mday)
            return i18n.makeString(QUESTS.ITEM_TIMER_TILLSTART_DAYS) % days
        return time.strftime(i18n.makeString(QUESTS.ITEM_TIMER_TILLSTART_HOURS), gmtime) if _ONE_DAY >= timeValue > _ONE_HOUR else time.strftime(i18n.makeString(QUESTS.ITEM_TIMER_TILLSTART_MIN), gmtime)

    @classmethod
    def _getDateTimeString(cls, timeValue):
        return '{0:>s} {1:>s}'.format(BigWorld.wg_getLongDateFormat(timeValue), BigWorld.wg_getShortTimeFormat(timeValue))

    @classmethod
    def _getDailyProgressResetTime(cls):
        return BigWorld.player().serverSettings['regional_settings']['starting_time_of_a_new_day']

    @classmethod
    def _getEventsByIDs(cls, ids, svrEvents):
        result = {}
        for eID in ids:
            if eID in svrEvents:
                result[eID] = svrEvents[eID]

        return result

    def _getStatus(self):
        return (self.EVENT_STATUS.NONE, '')

    def _getBonusCount(self):
        return self.NO_BONUS_COUNT

    def _getProgressValues(self, svrEvents=None, pCur=None, pPrev=None):
        return (0, formatters.PROGRESS_BAR_TYPE.NONE, None)

    def _getSubQuests(self, svrEvents=None):
        return ([], [])

    def _getBonuses(self, svrEvents):
        result = []
        for b in self.event.getBonuses().itervalues():
            if b.isShowInGUI():
                result.append(b.format())

        return {'awardsStr': ', '.join(result),
         'openedQuests': []}

    def _getDescription(self):
        return None

    def _getConditionsOld(self):
        return []

    def _getRequirements(self, svrEvents):
        return []

    def _getConditionsTitle(self):
        return i18n.makeString('#quests:details/conditions/label')

    def _getConditionsDescription(self):
        pass

    def _getTopConditions(self, svrEvents):
        return []

    def _getConditions(self, svrEvents):
        return []

    def _getTimerMsg(self):
        startTimeLeft = self.event.getStartTimeLeft()
        if startTimeLeft > 0:
            if startTimeLeft > START_TIME_LIMIT:
                fmt = self._getDateTimeString(self.event.getStartTime())
            else:
                fmt = self._getTillTimeString(startTimeLeft)
            return makeHtmlString('html_templates:lobby/quests', 'timerTillStart', {'time': fmt})
        if FINISH_TIME_LEFT_TO_SHOW > self.event.getFinishTimeLeft() > 0:
            gmtime = time.gmtime(self.event.getFinishTimeLeft())
            if gmtime.tm_hour > 0:
                fmt = i18n.makeString(QUESTS.ITEM_TIMER_TILLFINISH_LONGFORMAT)
            else:
                fmt = i18n.makeString(QUESTS.ITEM_TIMER_TILLFINISH_SHORTFORMAT)
            return makeHtmlString('html_templates:lobby/quests', 'timerTillFinish', {'time': time.strftime(fmt, gmtime)})

    def _getActiveDateTimeString(self):
        i18nKey, args = None, {}
        if self.event.getStartTimeLeft() > 0:
            i18nKey = '#quests:details/header/activeDuration'
            args = {'startTime': self._getDateTimeString(self.event.getStartTime()),
             'finishTime': self._getDateTimeString(self.event.getFinishTime())}
        elif self.event.getFinishTimeLeft() <= _HALF_YEAR:
            i18nKey = '#quests:details/header/tillDate'
            args = {'finishTime': self._getDateTimeString(self.event.getFinishTime())}
        if i18nKey is not None:
            if len(self.event.getWeekDays()):
                days = ', '.join([ i18n.makeString('#menu:day/%d' % idx) for idx in self.event.getWeekDays() ])
                i18nKey += 'Days'
                args['days'] = days
            else:
                intervals = self.event.getActiveTimeIntervals()
                if len(intervals):
                    times = []
                    for low, high in intervals:
                        times.append('%s - %s' % (BigWorld.wg_getShortTimeFormat(low), BigWorld.wg_getShortTimeFormat(high)))

                    i18nKey += 'Times'
                    times = ', '.join(times)
                    args['times'] = times
        return i18n.makeString(i18nKey, **args)


class _QuestInfo(_EventInfo):
    PROGRESS_TOOLTIP_MAX_ITEMS = 4

    def _getBonusCount(self):
        return self.event.getBonusCount() if not self.event.isCompleted() and (self.event.getBonusLimit() is None or self.event.getBonusLimit() > 1) else self.NO_BONUS_COUNT

    def _getBonuses(self, svrEvents):
        result = []
        for b in self.event.getBonuses().itervalues():
            if b.isShowInGUI():
                result.append(b.format())

        parents = [ qID for _, qIDs in self.event.getParents().iteritems() for qID in qIDs ]
        openedQuests = []
        for qID, q in self._getEventsByIDs(parents, svrEvents or {}).iteritems():
            openedQuests.append(formatters.packTextBlock(i18n.makeString('#quests:bonuses/item/task', q.getUserName()), questID=qID))

        return {'awardsStr': ', '.join(result),
         'openedQuests': formatters.todict(openedQuests)}

    def _getStatus(self):
        if self.event.isCompleted():
            if self.event.bonusCond.isDaily():
                msg = i18n.makeString('#quests:details/status/completed/daily', time=self._getTillTimeString(_ONE_DAY - game_control.g_instance.gameSession.serverRegionalTime))
            else:
                msg = i18n.makeString('#quests:details/status/completed')
            return (self.EVENT_STATUS.COMPLETED, msg)
        else:
            isAvailable, errorMsg = self.event.isAvailable()
            if not isAvailable:
                timeLeftInfo = self.event.getNearestActivityTimeLeft()
                if errorMsg in ('in_future', 'invalid_weekday', 'invalid_time_interval') and timeLeftInfo is not None:
                    msg = i18n.makeString('#quests:details/status/notAvailable/%s' % errorMsg, time=self._getTillTimeString(timeLeftInfo[0]))
                else:
                    msg = i18n.makeString('#quests:details/status/notAvailable/%s' % errorMsg)
                return (self.EVENT_STATUS.NOT_AVAILABLE, msg)
            bonus = self.event.bonusCond
            bonusLimit = bonus.getBonusLimit()
            if bonusLimit is None:
                msg = i18n.makeString(QUESTS.DETAILS_HEADER_COMPLETION_UNLIMITED)
            else:
                groupBy = bonus.getGroupByValue()
                if bonus.isDaily():
                    key = QUESTS.DETAILS_HEADER_COMPLETION_DAILY
                    if groupBy is not None:
                        key = '#quests:details/header/completion/daily/groupBy%s' % groupBy.capitalize()
                else:
                    key = QUESTS.DETAILS_HEADER_COMPLETION_SINGLE
                    if groupBy is not None:
                        key = '#quests:details/header/completion/single/groupBy%s' % groupBy.capitalize()
                msg = i18n.makeString(key, count=bonusLimit)
            return (self.EVENT_STATUS.NONE, msg)

    def _getProgressValues(self, svrEvents=None, pCur=None, pPrev=None):
        result = (0, formatters.PROGRESS_BAR_TYPE.NONE, None)
        if self.event.isCompleted():
            return result
        else:
            avgProgresses = self.event.bonusCond.getAvgProgressPerGroup(pCur, pPrev)
            if len(avgProgresses):
                groupBy = self.event.bonusCond.getGroupByValue()
                (groupByKey, percents), nearestProgs = avgProgresses[0], avgProgresses[1:]
                progressType = formatters.PROGRESS_BAR_TYPE.COMMON
                tooltip = None
                if groupBy is not None and groupByKey is not None:
                    name, names = ('', '')
                    if groupBy == 'vehicle':
                        name = g_itemsCache.items.getItemByCD(groupByKey).shortUserName
                        names = [ g_itemsCache.items.getItemByCD(intCD).shortUserName for intCD, _ in nearestProgs ]
                    elif groupBy == 'nation':
                        name = i18n.makeString('#menu:nations/%s' % groupByKey)
                        names = [ i18n.makeString('#menu:nations/%s' % n) for n, _ in nearestProgs ]
                    elif groupBy == 'class':
                        name = i18n.makeString('#menu:classes/%s' % groupByKey)
                        names = [ i18n.makeString('#menu:classes/%s' % n) for n, _ in nearestProgs ]
                    elif groupBy == 'level':

                        def makeLvlStr(lvl):
                            return i18n.makeString(QUESTS.TOOLTIP_PROGRESS_GROUPBY_NOTE_LEVEL, int2roman(lvl))

                        name = makeLvlStr(int(groupByKey.replace('level ', '')))
                        names = [ makeLvlStr(int(l.replace('level ', ''))) for l, _ in nearestProgs ]
                    note = None
                    if len(names):
                        note = makeHtmlString('html_templates:lobby/quests/tooltips/progress', 'note', {'names': ', '.join(names[:self.PROGRESS_TOOLTIP_MAX_ITEMS])})
                    else:
                        tooltip = {'header': i18n.makeString(QUESTS.TOOLTIP_PROGRESS_GROUPBY_HEADER),
                         'body': makeHtmlString('html_templates:lobby/quests/tooltips/progress', 'body', {'name': name}),
                         'note': note}
                else:
                    return (percents, progressType, tooltip)
            return result

    def _getConditionsOld(self):
        result = []
        if self.event.getDescription():
            result.append({'descr': self.event.getDescription()})
        for condName, cond in self.event.getConditions().iteritems():
            if cond.isShowInGUI():
                if cond.getName() == 'meta':
                    result.append(formatters.packCondition(descr=cond.parse()))
                else:
                    vehs = []
                    for v in cond.parse():
                        vehs.append(formatters.packVehicleData(v))

                    if len(vehs):
                        result.append(formatters.packCondition(descr=i18n.makeString('#quests:details/conditions/%s' % cond.getName()), vehicles=vehs))

        return None if not len(result) else [{'title': i18n.makeString(QUESTS.DETAILS_CONDITIONS_TITLE),
          'elements': result}]

    def _getSubQuests(self, svrEvents=None):
        childrenTasks = []
        parentTasks = []

        def pack(qList, title='', noProgressInfo=False):
            result = []
            for q in sorted(qList, key=operator.methodcaller('getID')):
                result.append({'title': title,
                 'questInfo': _QuestInfo(q).getInfo(svrEvents, noProgressInfo=noProgressInfo)})

            return result

        children = [ qID for _, qIDs in self.event.getChildren().iteritems() for qID in qIDs ]
        children = self._getEventsByIDs(children, svrEvents or {})
        if len(children):
            childrenTasks = pack(children.values(), i18n.makeString(QUESTS.DETAILS_TASKS_SUBTASK))
        parents = [ qID for _, qIDs in self.event.getParents().iteritems() for qID in qIDs ]
        parents = self._getEventsByIDs(parents, svrEvents or {})
        if len(parents):
            parentTasks = pack(parents.values(), i18n.makeString(QUESTS.DETAILS_TASKS_STRATEGIC))
        allTasks = parentTasks + childrenTasks
        return (allTasks, [])

    def _getRequirements(self, svrEvents):
        result = []
        accReqsFmt = self.event.accountReqs.format(svrEvents)
        if accReqsFmt is not None:
            result.append(formatters.todict(accReqsFmt))
        vehReqsFmt = self.event.vehicleReqs.format(svrEvents)
        if vehReqsFmt is not None:
            result.append(formatters.todict(vehReqsFmt))
        return result

    def _getTopConditions(self, svrEvents):
        result = []
        preBattleFmt = self.event.preBattleCond.format(svrEvents)
        if preBattleFmt is not None:
            result.extend(preBattleFmt)
        descr = self.event.getDescription()
        if descr:
            result.append(formatters.packTextBlock(formatters.formatGray(descr)))
        return formatters.todict(result)

    def _getConditions(self, svrEvents):
        subBlocks = []
        bonus = self.event.bonusCond
        bonusConds = bonus.getConditions()
        battlesLeft, battlesCount, inrow = None, None, False
        if bonusConds is not None:
            battles = bonusConds.find('battles')
            if battles is not None:
                battlesCount = battles._getTotalValue()
                if not self.event.isCompleted() and bonus.getGroupByValue() is None:
                    progress = battles.getProgressPerGroup()
                    if None in progress:
                        curProg, totalProg, _, _ = progress[None]
                        battlesLeft = totalProg - curProg
        bonusFmtConds = bonus.format(svrEvents)
        if len(bonusFmtConds):
            subBlocks.extend(formatters.indexing(bonusFmtConds))
        postBattleFmtConds = self.event.postBattleCond.format(svrEvents)
        if len(postBattleFmtConds):
            if len(bonusFmtConds):
                subBlocks.append(formatters.packSeparator(label=i18n.makeString('#quests:details/conditions/postBattle/separator')))
            else:
                subBlocks.extend(formatters.indexing(postBattleFmtConds))
        if bonus.isDaily():
            regionalSettings = BigWorld.player().serverSettings['regional_settings']
            subBlocks.append(formatters.packTextBlock(label=time.strftime(formatters.formatYellow('#quests:details/conditions/postBattle/dailyReset'), time.localtime(regionalSettings['starting_time_of_a_new_day'] * _ONE_HOUR))))
        result = []
        if len(subBlocks):
            result.append(formatters.packConditionsBlock(battlesCount, battlesLeft, bonus.isInRow(), conditions=subBlocks))
        if bonus.getGroupByValue() is not None:
            progressesFmt = bonus.formatGroupByProgresses(svrEvents)
            if len(progressesFmt):
                result.append(formatters.packTopLevelContainer(i18n.makeString('#quests:details/conditions/groupBy/%s' % bonus.getGroupByValue()), subBlocks=progressesFmt, isResizable=len(progressesFmt) > 5))
        return formatters.todict(result)


class _ActionInfo(_EventInfo):

    @classmethod
    def _getDateTimeString(cls, timeValue):
        return '{0:>s}'.format(BigWorld.wg_getLongDateFormat(timeValue))

    def _getDescription(self):
        descr = self.event.getDescription()
        return None if not len(descr) else {'descr': descr}

    def _getConditionsTitle(self):
        return None

    def _getConditionsDescription(self):
        descr = self.event.getDescription()
        return formatters.formatBright(descr) if descr else None

    def _getConditions(self, svrEvents):
        modifiers = defaultdict(list)
        for m in self.event.getModifiers():
            fmtData = m.format()
            if fmtData is not None:
                modifiers[m.getType()].extend(fmtData)

        result = []
        if len(modifiers[ACTION_MODIFIER_TYPE.DISCOUNT]):
            result.append(formatters.packTopLevelContainer(i18n.makeString(QUESTS.DETAILS_MODIFIERS_TITLE_DISCOUNT), subBlocks=modifiers[ACTION_MODIFIER_TYPE.DISCOUNT]))
        if len(modifiers[ACTION_MODIFIER_TYPE.SELLING]):
            result.append(formatters.packTopLevelContainer(i18n.makeString(QUESTS.DETAILS_MODIFIERS_TITLE_SELLING), subBlocks=modifiers[ACTION_MODIFIER_TYPE.SELLING]))
        return formatters.todict(result)


def getEventInfoData(event):
    if event.getType() in (constants.EVENT_TYPE.BATTLE_QUEST, constants.EVENT_TYPE.TOKEN_QUEST):
        return _QuestInfo(event)
    return _ActionInfo(event) if event.getType() == constants.EVENT_TYPE.ACTION else _EventInfo(event)


def getEventInfo(event, svrEvents=None, noProgressInfo=False):
    return getEventInfoData(event).getInfo(svrEvents, noProgressInfo=noProgressInfo)


def getEventDetails(event, svrEvents=None):
    return getEventInfoData(event).getDetails2(svrEvents)


def getEventPostBattleInfo(event, svrEvents=None, pCur=None, pPrev=None, isProgressReset=False, isCompleted=False):
    return getEventInfoData(event).getPostBattleInfo(svrEvents, pCur or {}, pPrev or {}, isProgressReset, isCompleted)


def isNewEvent(svrEvent, storedSettings):
    if svrEvent.isAvailable()[0]:
        setting = 'visited'
    else:
        setting = 'naVisited'
    return svrEvent.getID() not in storedSettings[setting] and not svrEvent.isCompleted() and not svrEvent.isOutOfDate()


def getNewEvents(svrEvents):
    storedSettings = AccountSettings.getSettings('quests')
    return filter(lambda e: isNewEvent(e, storedSettings), svrEvents.itervalues())


def visitEventGUI(event):
    if event is None:
        return
    else:
        s = dict(AccountSettings.getSettings('quests'))
        settings = ['naVisited']
        if event.isAvailable()[0]:
            settings.append('visited')
        isSettingsChanged = False
        for setting in settings:
            if event.getID() not in set(s[setting]):
                s[setting] = tuple(set(s[setting]) | {event.getID()})
                isSettingsChanged = True

        if not isSettingsChanged:
            return
        s['lastVisitTime'] = time.time()
        AccountSettings.setSettings('quests', s)
        g_eventBus.handleEvent(events.LobbySimpleEvent(events.LobbySimpleEvent.EVENTS_UPDATED))
        return


def updateEventsSettings(svrEvents):
    s = dict(AccountSettings.getSettings('quests'))
    completed = set((e.getID() for e in svrEvents.itervalues() if e.isCompleted()))
    s['visited'] = tuple(set(s.get('visited', [])).difference(completed))
    s['naVisited'] = tuple(set(s.get('naVisited', [])).difference(completed))
    AccountSettings.setSettings('quests', s)