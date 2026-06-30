# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/vo_conterters.py
# Compiled at: 2014-01-11 09:43:01
import BigWorld
from constants import VEHICLE_CLASS_INDICES, VEHICLE_CLASSES
from debug_utils import LOG_ERROR
from gui import makeHtmlString
from gui.Scaleform.daapi.view.lobby.cyberSport import PLAYER_GUI_STATUS, SLOT_LABEL
from gui.Scaleform.locale.CYBERSPORT import CYBERSPORT
from gui.prb_control import settings
from gui.prb_control.settings import UNIT_GUI_ERROR
from gui.shared.ItemsCache import g_itemsCache
from helpers import i18n
from messenger import g_settings
from messenger.m_constants import USER_GUI_TYPE
from messenger.storage import storage_getter
from nations import INDICES as NATIONS_INDICES, NAMES as NATIONS_NAMES

def getPlayerStatus(slotState, pInfo):
    status = PLAYER_GUI_STATUS.NORMAL
    if slotState.isClosed:
        status = PLAYER_GUI_STATUS.LOCKED
    elif pInfo is not None:
        if pInfo.isCreator():
            status = PLAYER_GUI_STATUS.BATTLE if pInfo.isInArena() else PLAYER_GUI_STATUS.CREATOR
        elif pInfo.isInArena():
            status = PLAYER_GUI_STATUS.BATTLE
        elif pInfo.isReady:
            status = PLAYER_GUI_STATUS.READY
    return status


def makeSlotLabel(unitState, slotState, isCreator=False, vehCount=0):
    slotLabel = SLOT_LABEL.DEFAULT
    if slotState.isFree:
        if unitState.isLocked():
            template = SLOT_LABEL.LOCKED
        elif not isCreator and vehCount == 0:
            template = SLOT_LABEL.NOT_AVAILABLE
        else:
            template = SLOT_LABEL.EMPTY
        slotLabel = makeHtmlString('html_templates:lobby/cyberSport/unit', template)
    elif slotState.isClosed:
        slotLabel = makeHtmlString('html_templates:lobby/cyberSport/unit', SLOT_LABEL.CLOSED)
    return slotLabel


def makeVehicleVO(vehicle):
    return None if vehicle is None else {'intCD': vehicle.intCD,
     'nationID': vehicle.nationID,
     'name': vehicle.name,
     'userName': vehicle.userName,
     'shortUserName': vehicle.shortUserName,
     'level': vehicle.level,
     'type': vehicle.type,
     'smallIconPath': '../maps/icons/vehicle/small/{0}.png'.format(vehicle.name.replace(':', '-')),
     'isReadyToFight': vehicle.isReadyToFight}


def makePlayerVO(pInfo, user, colorGetter, isPlayerSpeaking=False):
    if user is not None:
        colors = colorGetter(user.getGuiType())
        chatRoster = user.getRoster()
    else:
        chatRoster = 0
        colors = colorGetter(USER_GUI_TYPE.OTHER)
    return {'isInvite': pInfo.isInvite(),
     'isSelf': pInfo.isCurrentPlayer(),
     'databaseID': pInfo.dbID,
     'isCommander': pInfo.isCreator(),
     'name': pInfo.name,
     'clan': pInfo.clanAbbrev,
     'region': pInfo.getRegion(),
     'colors': colors,
     'rating': BigWorld.wg_getIntegralFormat(pInfo.rating),
     'readyState': pInfo.isReady,
     'chatRoster': chatRoster,
     'isPlayerSpeaking': isPlayerSpeaking,
     'isOffline': pInfo.isOffline(),
     'igrType': pInfo.igrType}


def makeTotalLevelLabel(unitStats):
    hasError = False
    if unitStats.curTotalLevel > unitStats.maxTotalLevel:
        label = makeHtmlString('html_templates:lobby/cyberSport/unit', 'levelError', {'sumLevels': unitStats.curTotalLevel})
        hasError = True
    else:
        label = makeHtmlString('html_templates:lobby/cyberSport/unit', 'sumLevelLabel', {'sumLevels': unitStats.curTotalLevel})
    return (hasError, label)


def makeUnitStateLabel(unitState):
    return makeHtmlString('html_templates:lobby/cyberSport', 'teamUnlocked' if unitState.isOpened() else 'teamLocked', {})


def _getSlotsData(unitIdx, unit, unitState, pInfo, slotsIter, app=None, inSearch=False):
    isPlayerCreator = pInfo.isCreator()
    isPlayerInSlot = pInfo.isInSlot
    slots = []
    userGetter = storage_getter('users')().getUser
    colorGetter = g_settings.getColorScheme('rosters').getColors
    vehicleGetter = g_itemsCache.items.getItemByCD
    if app:
        isPlayerSpeaking = app.voiceChatManager.isPlayerSpeaking
    else:
        isPlayerSpeaking = lambda dbID: False
    for slotInfo in slotsIter:
        index = slotInfo.index
        slotState = slotInfo.state
        player = slotInfo.player
        vehicle = slotInfo.vehicle
        canAssign, vehicles = pInfo.canAssignToSlot(index)
        vehCount = len(vehicles)
        slotLevel = 0
        vehicleVO = None
        slotPlayerUI = None
        if player is not None:
            dbID = player.dbID
            slotPlayerUI = makePlayerVO(player, userGetter(dbID), colorGetter, isPlayerSpeaking(dbID))
            if vehicle:
                if 'vehLevel' in vehicle:
                    slotLevel = vehicle['vehLevel']
                if 'vehTypeCompDescr' in vehicle:
                    vehicleVO = makeVehicleVO(vehicleGetter(vehicle['vehTypeCompDescr']))
        else:
            slotLabel = makeSlotLabel(unitState, slotState, isPlayerCreator, vehCount)
            playerStatus = getPlayerStatus(slotState, player)
            if inSearch:
                restrictions = []
            else:
                restrictions = makeUnitRosterVO(unit, pInfo, index=index)['conditions']
            slot = {'unitIdx': unitIdx,
             'isCommanderState': isPlayerCreator,
             'isCurrentUserInSlot': isPlayerInSlot,
             'playerStatus': playerStatus,
             'isClosed': slotState.isClosed,
             'isFreezed': unitState.isLocked(),
             'slotLabel': slotLabel,
             'player': slotPlayerUI,
             'canBeTaken': canAssign,
             'compatibleVehiclesCount': vehCount,
             'selectedVehicle': vehicleVO,
             'selectedVehicleLevel': 1 if slotState.isClosed else slotLevel,
             'restrictions': restrictions}
            slots.append(slot)

    return slots


def makeSlotsVOs(unitFunctional, unitIdx=None, app=None):
    fullData = unitFunctional.getUnitFullData(unitIdx=unitIdx)
    if fullData is None:
        return {}
    else:
        unit, unitState, unitStats, pInfo, slotsIter = fullData
        slots = _getSlotsData(unitIdx, unit, unitState, pInfo, slotsIter, app)
        isRosterSet = unit.isRosterSet(ignored=settings.CREATOR_ROSTER_SLOT_INDEXES)
        return (isRosterSet, slots)


def makeUnitShortVO(unitFunctional, unitIdx=None, app=None):
    fullData = unitFunctional.getUnitFullData(unitIdx=unitIdx)
    if fullData is None:
        return {}
    else:
        unit, unitState, _, pInfo, slotsIter = fullData
        return {'isFreezed': unitState.isLocked(),
         'hasRestrictions': unit.isRosterSet(ignored=settings.CREATOR_ROSTER_SLOT_INDEXES),
         'slots': _getSlotsData(unitIdx, unit, unitState, pInfo, slotsIter, app, True),
         'description': unit.getComment()}


def makeUnitVO(unitFunctional, unitIdx=None, app=None):
    fullData = unitFunctional.getUnitFullData(unitIdx=unitIdx)
    if fullData is None:
        return {}
    else:
        unit, unitState, unitStats, pInfo, slotsIter = fullData
        isPlayerCreator = pInfo.isCreator()
        sumLevelsError, sumLevelsStr = makeTotalLevelLabel(unitStats)
        return {'isCommander': isPlayerCreator,
         'isFreezed': unitState.isLocked(),
         'hasRestrictions': unit.isRosterSet(ignored=settings.CREATOR_ROSTER_SLOT_INDEXES),
         'statusLbl': makeUnitStateLabel(unitState),
         'statusValue': unitState.isOpened(),
         'sumLevels': sumLevelsStr,
         'sumLevelsError': sumLevelsError,
         'slots': _getSlotsData(unitIdx, unit, unitState, pInfo, slotsIter, app),
         'description': unit.getComment()}


def makeUnitRosterVO(unit, pInfo, index=None):
    vehicleGetter = g_itemsCache.items.getItemByCD
    if index is None:
        vehiclesData = pInfo.getVehiclesToSlots().keys()
        conditions = [None, None]
    else:
        slots = unit.getRoster().slots
        rosterSlotConditions = [None, None]
        rosterSlotIdx = index * 2
        if rosterSlotIdx in slots:
            rosterSlotConditions[0] = slots[rosterSlotIdx]
        else:
            rosterSlotIdx += 1
            if rosterSlotIdx in slots:
                rosterSlotConditions[1] = slots[rosterSlotIdx]
            else:
                conditions = []
                for rosterSlot in rosterSlotConditions:
                    if rosterSlot is None:
                        conditions.append(None)
                        continue
                    vehTypeCD = rosterSlot.vehTypeCompDescr
                    if vehTypeCD is not None:
                        conditions.append({'vehicle': makeVehicleVO(vehicleGetter(vehTypeCD))})
                    else:
                        params = {'nationIDRange': tuple(),
                         'vTypeRange': tuple(),
                         'vLevelRange': tuple()}
                        isDefault = True
                        nationMask = rosterSlot.nationMask
                        if nationMask != 255:
                            params['nationIDRange'] = filter(lambda k: 1 << NATIONS_INDICES[k] & nationMask, NATIONS_NAMES)
                            isDefault = False
                        else:
                            vehClassMask = rosterSlot.vehClassMask
                            if vehClassMask != 255:
                                params['vTypeRange'] = filter(lambda k: 1 << VEHICLE_CLASS_INDICES[k] & vehClassMask, VEHICLE_CLASSES)
                                isDefault = False
                            else:
                                levels = rosterSlot.levels
                                if levels != (1, 8):
                                    params['vLevelRange'] = levels
                                    isDefault = False
                                if isDefault:
                                    conditions.append(None)
                                else:
                                    conditions.append(params)

                vehiclesData = pInfo.getVehiclesToSlot(index)
    vehicleVOs = map(lambda vehTypeCD: makeVehicleVO(vehicleGetter(vehTypeCD)), vehiclesData)
    return getUnitRosterModel(vehicleVOs, conditions, pInfo.isCreator())


def getUnitRosterModel(vehiclesData, conditions, isCreator):
    return {'vehicles': vehiclesData,
     'conditions': conditions,
     'isCreator': isCreator}


def getUnitRosterData(unitFunctional, unitIdx=None, index=None):
    _, unit = unitFunctional.getUnit(unitIdx)
    if unit is None:
        result = {}
    else:
        result = makeUnitRosterVO(unit, unitFunctional.getPlayerInfo(unitIdx=unitIdx), index=index)
    return result


def makeActionButtonVO(functional):
    if functional.isCreator():
        result = _makeStartBattleButtonVO(functional)
    else:
        result = _makeReadyButtonVO(functional)
    return result


def _makeStartBattleButtonVO(functional):
    isEnabled = False
    stateString = ''
    stateColor = 'orange'
    stats = functional.getStats()
    vInfo = functional.getVehicleInfo()
    if stats.curTotalLevel > stats.maxTotalLevel:
        stateColor = 'red'
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_LEVELERROR)
    elif vInfo.isEmpty():
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_NOVEHICLE)
    elif not vInfo.isReadyToBattle():
        stateColor = 'red'
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_VEHICLEINNOTREADY)
    elif stats.occupiedSlotsCount <= 1:
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_NOTFULLUNIT)
        isEnabled = stats.occupiedSlotsCount == 1 and not functional.getPlayerInfo().isInArena()
    elif stats.readyCount < stats.occupiedSlotsCount:
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_WAITING)
    elif stats.maxTotalLevel - stats.curTotalLevel < stats.openedSlotsCount - stats.occupiedSlotsCount:
        stateColor = 'red'
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_OPENSLOTS_LEVELERROR)
    elif stats.readyCount == stats.occupiedSlotsCount:
        isEnabled = not functional.getState().isInIdle() and not functional.getPlayerInfo().isInArena()
        stateColor = 'green'
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_READY)
    return {'stateString': stateString,
     'stateColor': stateColor,
     'label': CYBERSPORT.WINDOW_UNIT_FIGHT,
     'isEnabled': isEnabled}


_candidateErrors = {UNIT_GUI_ERROR.UNIT_IS_FULL: (CYBERSPORT.WINDOW_UNIT_MESSAGE_CANDIDATE_UNITISFULL, 'orange'),
 UNIT_GUI_ERROR.VEHICLES_NOT_FOUND: (CYBERSPORT.WINDOW_UNIT_MESSAGE_CANDIDATE_INVALIDVEHICLES, 'red'),
 UNIT_GUI_ERROR.UNIT_IS_LOCKED: (CYBERSPORT.WINDOW_UNIT_MESSAGE_CANDIDATE_LOCKEDUNITS, 'orange')}

def _makeReadyButtonVO(functional):
    isEnabled = False
    stateColor = 'green'
    pInfo = functional.getPlayerInfo()
    vInfo = functional.getVehicleInfo()
    if not pInfo.isInSlot:
        canAssign, error = pInfo.canAssignToSlots()
        if not canAssign:
            if error in _candidateErrors:
                stateString, stateColor = _candidateErrors[error]
            else:
                stateString = ''
                LOG_ERROR('Error message not found', error)
        else:
            stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_CANDIDATE)
    elif vInfo.isEmpty():
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_NOVEHICLE)
    elif not vInfo.isReadyToBattle():
        stateColor = 'red'
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_VEHICLEINNOTREADY)
    elif pInfo.isReady:
        isEnabled = not functional.getState().isInIdle() and not functional.getPlayerInfo().isInArena()
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_WAITING)
    else:
        isEnabled = not functional.getState().isInIdle() and not functional.getPlayerInfo().isInArena()
        stateString = i18n.makeString(CYBERSPORT.WINDOW_UNIT_MESSAGE_GETREADY)
    if pInfo.isReady:
        label = CYBERSPORT.WINDOW_UNIT_NOTREADY
    else:
        label = CYBERSPORT.WINDOW_UNIT_READY
    return {'stateString': stateString,
     'stateColor': stateColor,
     'label': label,
     'isEnabled': isEnabled}