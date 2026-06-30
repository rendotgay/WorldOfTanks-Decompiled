# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/prb_control/functional/unit.py
# Compiled at: 2014-01-24 04:43:10
import time
from CurrentVehicle import g_currentVehicle
from UnitBase import UNIT_SLOT, INV_ID_CLEAR_VEHICLE, UNIT_ROLE, UNIT_ERROR
import account_helpers
from account_helpers.AccountSettings import AccountSettings
from adisp import process
from constants import PREBATTLE_TYPE, REQUEST_COOLDOWN
from debug_utils import LOG_ERROR, LOG_DEBUG, LOG_CURRENT_EXCEPTION
from gui import prb_control, DialogsInterface, SystemMessages
from gui.Scaleform.daapi.view.dialogs import I18nConfirmDialogMeta
from gui.Scaleform.daapi.view.dialogs import I18nInfoDialogMeta
from gui.Scaleform.daapi.view.dialogs.CyberSportDialogMeta import CyberSportDialogMeta
from gui.prb_control import events_dispatcher, context, info, settings
from gui.prb_control import getClientUnitBrowser, isParentControlActivated
from gui.prb_control.ctrl_events import g_prbCtrlEvents
from gui.prb_control.formatters import messages
from gui.prb_control.functional import interfaces
from gui.prb_control.functional import unit_ext
from gui.prb_control.restrictions.interfaces import IUnitPermissions
from gui.prb_control.restrictions.permissions import UnitPermissions
from gui.shared import g_itemsCache, REQ_CRITERIA
from helpers import time_utils
from items import vehicles as core_vehicles

class UnitEntry(interfaces.IPrbEntry):

    def __init__(self):
        super(UnitEntry, self).__init__()

    def create(self, ctx, callback=None):
        if not isinstance(ctx, context.CreateUnitCtx):
            LOG_ERROR('Invalid context to create unit', ctx)
            if callback:
                callback(False)
        elif not prb_control.hasModalEntity() or ctx.isForced():
            unitMgr = prb_control.getClientUnitMgr()
            if unitMgr:
                ctx.startProcessing(callback=callback)
                unitMgr.create(ctx.getRosterID())
            else:
                LOG_ERROR('Unit manager is not defined')
        else:
            LOG_ERROR('First, player has to confirm exit from the current prebattle/unit')
            if callback:
                callback(False)

    def join(self, ctx, callback=None):
        if not isinstance(ctx, context.JoinUnitCtx):
            LOG_ERROR('Invalid context to join in unit', ctx)
            if callback:
                callback(False)
        elif not prb_control.hasModalEntity() or ctx.isForced():
            unitMgr = prb_control.getClientUnitMgr()
            if unitMgr:
                ctx.startProcessing(callback=callback)
                unitMgr.join(ctx.getID(), slotIdx=ctx.getSlotIdx())
            else:
                LOG_ERROR('Unit manager is not defined')
        else:
            LOG_ERROR('First, player has to confirm exit from the current prebattle/unit')
            if callback:
                callback(False)

    def doAction(self, action, dispatcher=None):
        return False


class NoUnitFunctional(interfaces.IUnitFunctional):

    def __init__(self):
        self._exit = settings.FUNCTIONAL_EXIT.NO_FUNC

    def getExit(self):
        return self._exit

    def canPlayerDoAction(self):
        return (True, '')

    def doAction(self, action=None, dispatcher=None):
        result = False
        if action and action.actionName == settings.PREBATTLE_ACTION_NAME.UNIT:
            if not prb_control.hasModalEntity():
                self._exit = settings.FUNCTIONAL_EXIT.INTRO_UNIT
                g_prbCtrlEvents.onUnitIntroModeJoined()
                result = True
            else:
                LOG_ERROR('First, player has to confirm exit from the current prebattle/unit')
        return result


class IntroFunctional(interfaces.IUnitFunctional):

    def __init__(self, requestHandlers=None):
        self._exit = settings.FUNCTIONAL_EXIT.NO_FUNC
        self._listeners = []
        self._listReq = None
        RQ_TYPE = settings.REQUEST_TYPE
        if requestHandlers is None:
            self._requestHandlers = {RQ_TYPE.AUTO_SEARCH: self.doAutoSearch,
             RQ_TYPE.ACCEPT_SEARCH: self.acceptSearch,
             RQ_TYPE.DECLINE_SEARCH: self.declineSearch}
        else:
            self._requestHandlers = requestHandlers
        self._searchHandler = None
        self._hasEntity = False
        return

    def init(self):
        self._hasEntity = True
        self._searchHandler = unit_ext.UnitAutoSearchHandler(self)
        self._searchHandler.init()
        events_dispatcher.loadUnit()
        for listener in self._listeners:
            listener.onIntroUnitFunctionalInited()

    def fini(self, woEvents=False):
        if self._searchHandler is not None:
            self._searchHandler.fini()
            self._searchHandler = None
        self._requestHandlers.clear()
        self._hasEntity = False
        for listener in self._listeners:
            listener.onIntroUnitFunctionalFinished()

        if self._exit == settings.FUNCTIONAL_EXIT.NO_FUNC:
            events_dispatcher.unloadUnit()
        unit_ext.destroyListReq()
        return

    def initEvents(self, listener):
        if listener in self._listeners:
            if self._searchHandler:
                self._searchHandler.initEvents(listener)
        else:
            LOG_ERROR('Listener not found', listener)

    def addListener(self, listener):
        self._addListener(listener, interfaces.IIntroUnitListener)

    def removeListener(self, listener):
        if listener in self._listeners:
            self._listeners.remove(listener)
        else:
            LOG_ERROR('Listener not found', listener)

    def getListenerIterator(self):
        return iter(self._listeners)

    def getExit(self):
        return self._exit

    def setExit(self, exit):
        if exit in settings.FUNCTIONAL_EXIT.UNIT_RANGE:
            self._exit = exit

    def isConfirmToChange(self, exit=settings.FUNCTIONAL_EXIT.NO_FUNC):
        return exit != settings.FUNCTIONAL_EXIT.UNIT

    def getConfirmDialogMeta(self):
        return I18nConfirmDialogMeta('cyberSport/closeConfirmation')

    def canPlayerDoAction(self):
        return (False, '')

    def getUnit(self, unitIdx=None, safe=False):
        if unitIdx is None:
            LOG_ERROR('Unit index is not defined')
            return (None, None)
        else:
            if unitIdx in getClientUnitBrowser().results:
                unit = getClientUnitBrowser().results[unitIdx]['unit']
            else:
                unit = None
            return (unitIdx, unit)

    def getPrbType(self):
        return PREBATTLE_TYPE.UNIT

    def hasEntity(self):
        return self._hasEntity

    def getPlayerInfo(self, dbID=None, unitIdx=None):
        if dbID is None:
            dbID = account_helpers.getPlayerDatabaseID()
        unitIdx, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            pInfo = self._buildPlayerInfo(unitIdx, unit, dbID, unit.getPlayerSlotIdx(dbID), unit.getPlayer(dbID))
        else:
            pInfo = info.PlayerUnitInfo(dbID, unitIdx, unit)
        return pInfo

    def getReadyStates(self, unitIdx=None):
        _, unit = self.getUnit(unitIdx=unitIdx)
        result = []
        if unit:
            isSlotClosed = unit.isSlotClosed
            isPlayerReady = unit.isPlayerReadyInSlot
            for slotIdx in settings.ALL_SLOTS_RANGE:
                isClosed = isSlotClosed(slotIdx)
                result.append(isPlayerReady(slotIdx) if not isClosed else None)

        return result

    def getPermissions(self, dbID=None, unitIdx=None):
        pDbID = account_helpers.getPlayerDatabaseID()
        if dbID is None:
            dbID = pDbID
        _, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            isPlayerReady = False
            roles = 0
            players = unit.getPlayers()
            if dbID in players:
                roles |= players[dbID].get('role', roles)
                inSlots = unit.getPlayerSlots()
                if dbID in inSlots:
                    isPlayerReady = unit.isPlayerReadyInSlot(inSlots[dbID])
            else:
                return UnitPermissions(roles, unit._state, pDbID == dbID, isPlayerReady)
        else:
            return IUnitPermissions()
            return

    def isCreator(self, dbID=None, unitIdx=None):
        if dbID is None:
            dbID = account_helpers.getPlayerDatabaseID()
        _, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            result = UnitPermissions.isCreator(unit.getPlayers().get(dbID, {}).get('role', 0))
        else:
            result = False
        return result

    def getSlotState(self, slotIdx, unitIdx=None):
        _, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            slotState = info.SlotState(unit.isSlotClosed(slotIdx), unit.isSlotFree(slotIdx))
        else:
            slotState = info.SlotState()
        return slotState

    def getPlayers(self, unitIdx=None):
        unitIdx, unit = self.getUnit(unitIdx=unitIdx)
        result = {}
        if unit:
            slotGetter = unit.getPlayerSlotIdx
            players = unit.getPlayers()
            for dbID, data in players.iteritems():
                result[dbID] = self._buildPlayerInfo(unitIdx, unit, dbID, slotGetter(dbID), data)

        return result

    def getCandidates(self, unitIdx=None):
        unitIdx, unit = self.getUnit(unitIdx=unitIdx)
        if not unit:
            return {}
        players = unit.getPlayers()
        memberIDs = set((value['playerID'] for value in unit.getMembers().itervalues()))
        dbIDs = set(players.keys()).difference(memberIDs)
        result = {}
        for dbID, data in players.iteritems():
            if dbID not in dbIDs:
                continue
            result[dbID] = info.PlayerUnitInfo(dbID, unitIdx, unit, **data)

        return result

    def getRoster(self, unitIdx=None):
        unitIdx, unit = self.getUnit(unitIdx=unitIdx)
        return unit.getRoster() if unit else None

    def getVehicleInfo(self, dbID=None, unitIdx=None):
        if dbID is None:
            dbID = account_helpers.getPlayerDatabaseID()
        _, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            vehicles = unit.getVehicles()
            if dbID in vehicles:
                result = info.VehicleInfo(**vehicles[dbID])
            else:
                result = info.VehicleInfo()
        else:
            result = info.VehicleInfo()
        return result

    def getUnitFullData(self, unitIdx=None):
        unitIdx, unit = self.getUnit(unitIdx=unitIdx)
        if not unit:
            return None
        else:
            dbID = account_helpers.getPlayerDatabaseID()
            pInfo = self._buildPlayerInfo(unitIdx, unit, dbID, unit.getPlayerSlotIdx(dbID), unit.getPlayer(dbID))
            unitState = self._buildState(unit)
            unitStats = self._buildStats(unitIdx, unit)
            slotsIter = self._getSlotsIterator(unitIdx, unit)
            return (unit,
             unitState,
             unitStats,
             pInfo,
             slotsIter)

    def getState(self, unitIdx=None):
        _, unit = self.getUnit(unitIdx=unitIdx)
        if unit:
            unitState = self._buildState(unit)
        else:
            unitState = info.UnitState(0)
        return unitState

    def getStats(self, unitIdx=None):
        _, unit = self.getUnit(unitIdx=unitIdx)
        return info.UnitStats(0, 0, 0, 0, 0, 0) if not unit else self._buildStats(unitIdx, unit)

    def getComment(self, unitIdx=None):
        _, unit = self.getUnit(unitIdx=unitIdx)
        return unit.getComment() if unit else ''

    def request(self, ctx, callback=None):
        requestType = ctx.getRequestType()
        if requestType in self._requestHandlers:
            LOG_DEBUG('Unit request', ctx)
            self._requestHandlers[requestType](ctx, callback=callback)
        else:
            LOG_ERROR('Handler not found', ctx)
            if callback:
                callback(False)

    def reset(self):
        if self._searchHandler and self._searchHandler.isInSearch():
            self._searchHandler.stop()

    @process
    def doLeaveAction(self, dispatcher, ctx=None):
        meta = self.getConfirmDialogMeta()
        isConfirmed = yield DialogsInterface.showDialog(meta)
        if isConfirmed:
            if ctx is None:
                ctx = context.LeaveUnitCtx(waitingID='prebattle/leave')
            if dispatcher._setRequestCtx(ctx):
                self.leave(ctx)
        return

    def leave(self, ctx, callback=None):
        g_prbCtrlEvents.onUnitIntroModeLeft()
        if callback:
            callback(True)

    def doAutoSearch(self, ctx, callback=None):
        if ctx.isRequestToStart():
            if self._isParentControlActivated(callback=callback):
                return
            result = self._searchHandler.start(ctx.getVehTypes())
        else:
            result = self._searchHandler.stop()
        if callback:
            callback(result)

    def acceptSearch(self, _, callback=None):
        result = self._searchHandler.accept()
        if callback:
            callback(result)

    def declineSearch(self, _, callback=None):
        result = self._searchHandler.decline()
        if callback:
            callback(result)

    def getSelectedVehicles(self, section, useAll=True):
        accSettings = dict(AccountSettings.getSettings('unitWindow'))
        vehicles = accSettings.get(section, [])
        if vehicles or not useAll:
            selectedVehicles = []
            for v in vehicles:
                if g_itemsCache.items.getItemByCD(int(v)).isInInventory:
                    selectedVehicles.append(v)

        else:
            selectedVehicles = [ k for k, v in g_itemsCache.items.getVehicles(REQ_CRITERIA.INVENTORY).iteritems() if v.level <= settings.UNIT_MAX_VEHICLE_LEVEL ]
        return selectedVehicles

    def setSelectedVehicles(self, section, vehicles):
        settings = dict(AccountSettings.getSettings('unitWindow'))
        settings[section] = vehicles
        AccountSettings.setSettings('unitWindow', settings)

    def _buildPlayerInfo(self, unitIdx, unit, dbID, slotIdx=-1, data=None):
        if data is None:
            data = {}
        if slotIdx != -1:
            isReady = unit.isPlayerReadyInSlot(slotIdx)
            isInSlot = True
        else:
            isReady = False
            isInSlot = False
        return info.PlayerUnitInfo(dbID, unitIdx, unit, isReady=isReady, isInSlot=isInSlot, slotIdx=slotIdx, **data)

    def _buildState(self, unit):
        return info.UnitState(unit.getState(), isReady=unit.arePlayersReady(ignored=[settings.CREATOR_SLOT_INDEX]))

    def _buildStats(self, unitIdx, unit):
        readyCount = 0
        occupiedSlotsCount = 0
        openedSlotsCount = 0
        curTotalLevel = unit.getPointsSum()
        freeSlotsCount = 0
        isReadyInSlot = unit.isPlayerReadyInSlot
        isSlotFree = unit.isSlotFree
        isSlotClosed = unit.isSlotClosed
        isCreator = self.isCreator(unitIdx=unitIdx)
        for slotIdx in settings.ALL_SLOTS_RANGE:
            if isCreator and slotIdx == settings.CREATOR_SLOT_INDEX:
                readyCount += 1
            elif isReadyInSlot(slotIdx):
                readyCount += 1
            if not isSlotClosed(slotIdx):
                if not isSlotFree(slotIdx):
                    occupiedSlotsCount += 1
                else:
                    freeSlotsCount += 1
                openedSlotsCount += 1
            else:
                curTotalLevel += 1

        return info.UnitStats(readyCount, occupiedSlotsCount, openedSlotsCount, freeSlotsCount, curTotalLevel, settings.UNIT_MAX_TOTAL_LEVEL)

    def _getSlotsIterator(self, unitIdx, unit):
        players = unit.getPlayers()
        members = unit.getMembers()
        vehicles = unit.getVehicles()
        isPlayerReady = unit.isPlayerReadyInSlot
        isSlotClosed = unit.isSlotClosed
        isSlotFree = unit.isSlotFree
        for slotIdx in settings.ALL_SLOTS_RANGE:
            state = info.SlotState(isSlotClosed(slotIdx), isSlotFree(slotIdx))
            player = None
            vehicle = None
            if not state.isFree and slotIdx in members:
                dbID = members[slotIdx].get('playerID', -1L)
                if dbID in players:
                    player = info.PlayerUnitInfo(dbID, unitIdx, unit, isReady=isPlayerReady(slotIdx), isInSlot=True, slotIdx=slotIdx, **players[dbID])
                if dbID in vehicles:
                    vehicle = vehicles.get(dbID)
            else:
                yield info.SlotInfo(slotIdx, state, player, vehicle)

        return

    def _addListener(self, listener, clazz):
        if isinstance(listener, clazz):
            if listener not in self._listeners:
                self._listeners.append(listener)
            else:
                LOG_ERROR('Listener already added', listener)
        else:
            LOG_ERROR('Object is not extend {0:>s}'.format(clazz.__name__), listener)

    def _isParentControlActivated(self, callback=None):
        result = False
        if isParentControlActivated():
            events_dispatcher.showParentControlNotification()
            if callback:
                callback(False)
            else:
                result = True
        return result


class UnitFunctional(IntroFunctional):

    def __init__(self):
        RQ_TYPE = settings.REQUEST_TYPE
        handlers = {RQ_TYPE.ASSIGN: self.assign,
         RQ_TYPE.LOCK: self.lock,
         RQ_TYPE.CHANGE_OPENED: self.changeOpened,
         RQ_TYPE.CHANGE_COMMENT: self.changeComment,
         RQ_TYPE.SET_VEHICLE: self.setVehicle,
         RQ_TYPE.SET_PLAYER_STATE: self.setPlayerReady,
         RQ_TYPE.SET_ROSTERS_SLOTS: self.setRostersSlots,
         RQ_TYPE.CLOSE_SLOT: self.closeSlot,
         RQ_TYPE.SEND_INVITE: self.invite,
         RQ_TYPE.KICK: self.kick,
         RQ_TYPE.AUTO_SEARCH: self.doAutoSearch,
         RQ_TYPE.BATTLE_QUEUE: self.doBattleQueue}
        super(UnitFunctional, self).__init__(requestHandlers=handlers)
        self._requestsProcessor = None
        self._vehiclesWatcher = None
        self._lastErrorCode = UNIT_ERROR.OK
        return

    def canPlayerDoAction(self):
        state = self.getState()
        vInfo = self.getVehicleInfo()
        if self.isCreator():
            stats = self.getStats()
            validSlots = stats.readyCount == stats.occupiedSlotsCount
            vResult = not vInfo.isEmpty() and not state.isInIdle() and validSlots
        else:
            vResult = not vInfo.isEmpty() and not state.isInIdle()
        return (vResult, '')

    def init(self):
        self._hasEntity = True
        events_dispatcher.loadHangar()
        events_dispatcher.loadUnit()
        self._requestsProcessor = unit_ext.UnitRequestProcessor(self)
        self._requestsProcessor.init()
        self._vehiclesWatcher = unit_ext.InventoryVehiclesWatcher(self)
        self._vehiclesWatcher.init()
        self._addClientUnitListeners()
        state = self.getState()
        idle = state.isInIdle()
        if idle:
            timeLeftInIdle = self._getTimeLeftInIdle()
        else:
            timeLeftInIdle = 0
        for listener in self._listeners:
            listener.onUnitFunctionalInited()
            if idle:
                events_dispatcher.setUnitProgressInCarousel(True)
                listener.onUnitStateChanged(state, timeLeftInIdle)

        unit_ext.destroyListReq()

    def fini(self, woEvents=False):
        self._requestHandlers.clear()
        self._hasEntity = False
        if not woEvents:
            try:
                for listener in self._listeners:
                    listener.onUnitFunctionalFinished()

            except:
                LOG_CURRENT_EXCEPTION()

        if self._requestsProcessor:
            self._requestsProcessor.fini()
            self._requestsProcessor = None
        if self._vehiclesWatcher:
            self._vehiclesWatcher.fini()
            self._vehiclesWatcher = None
        self._removeClientUnitListeners()
        if self._exit == settings.FUNCTIONAL_EXIT.INTRO_UNIT:
            return
        else:
            if not woEvents:
                events_dispatcher.unloadUnit()
            else:
                events_dispatcher.removeUnitFromCarousel()
            return

    def rejoin(self):
        self._addClientUnitListeners()
        LOG_DEBUG('onUnitRejoin')
        for listener in self._listeners:
            listener.onUnitRejoin()

    def initEvents(self, listener):
        if listener in self._listeners:
            state = self.getState()
            if state.isInIdle():
                events_dispatcher.setUnitProgressInCarousel(True)
                listener.onUnitStateChanged(state, self._getTimeLeftInIdle())
        else:
            LOG_ERROR('Listener not found', listener)

    def isPlayerJoined(self, ctx):
        return ctx.getEntityType() is settings.CTRL_ENTITY_TYPE.UNIT and ctx.getID() == self.getID()

    def addListener(self, listener):
        self._addListener(listener, interfaces.IUnitListener)

    def setLastError(self, errorCode):
        self._lastErrorCode = errorCode

    def isKicked(self):
        return self._lastErrorCode in [UNIT_ERROR.KICKED_CANDIDATE, UNIT_ERROR.KICKED_PLAYER]

    def isConfirmToChange(self, exit=settings.FUNCTIONAL_EXIT.NO_FUNC):
        return self.getID() and self.getUnitIdx()

    def getConfirmDialogMeta(self):
        try:
            _, unit = self.getUnit()
        except ValueError:
            unit = None

        if unit and not unit.isIdle():
            return CyberSportDialogMeta(I18nInfoDialogMeta('cyberSport/leaveUnitDisabled'))
        else:
            return CyberSportDialogMeta(I18nConfirmDialogMeta('cyberSport/leaveUnit'))
            return

    def getID(self):
        return prb_control.getUnitMgrID()

    def getUnitIdx(self):
        return prb_control.getUnitIdx()

    def getUnit(self, unitIdx=None, safe=False):
        if unitIdx is None:
            unitIdx = self.getUnitIdx()
        return (unitIdx, prb_control.getUnit(unitIdx, safe=True))

    def hasLockedState(self):
        return self.getState().isInIdle()

    def isVehicleReadyToBattle(self):
        vInfo = self.getVehicleInfo()
        return not vInfo.isEmpty() and vInfo.isReadyToBattle()

    def leave(self, ctx, callback=None):
        ctx.startProcessing(callback)
        self._exit = ctx.getFuncExit()
        unitMgr = prb_control.getClientUnitMgr()
        unitMgr.leave()

    def assign(self, ctx, callback=None):
        slotIdx = ctx.getSlotIdx()
        dbID = ctx.getPlayerID()
        pInfo = self.getPlayerInfo(dbID=dbID)
        if pInfo.dbID == -1:
            LOG_ERROR('Player is not in unit', ctx)
            if callback:
                callback(False)
            else:
                return
        if pInfo.isCreator() and slotIdx != settings.CREATOR_SLOT_INDEX:
            LOG_ERROR('Creator can be in given slot only', ctx, settings.CREATOR_SLOT_INDEX)
            if callback:
                callback(False)
            else:
                return
        if slotIdx == UNIT_SLOT.REMOVE:
            self._unassign(ctx, callback=callback)
        else:
            if slotIdx not in settings.ALL_SLOTS_RANGE:
                LOG_ERROR('Index of slot is invalid', ctx)
                if callback:
                    callback(False)
                else:
                    return
            if not pInfo.isCreator() and slotIdx == settings.CREATOR_SLOT_INDEX:
                LOG_ERROR('In slot can be creator only', ctx)
                if callback:
                    callback(False)
                else:
                    return
            if pInfo.isInSlot or not self.getSlotState(slotIdx).isFree:
                if pInfo.slotIdx == slotIdx:
                    LOG_DEBUG('Player already assigned to slot', ctx)
                    if callback:
                        callback(True)
                    else:
                        return
                self._reassign(ctx, callback=callback)
            else:
                self._assign(ctx, callback=callback)

    def invite(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        if not pPermissions.canSendInvite():
            LOG_ERROR('Player can not send invites', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'invite', ctx.getDatabaseIDs(), ctx.getComment())
        info.setRequestCoolDown(settings.REQUEST_TYPE.SEND_INVITE, coolDown=REQUEST_COOLDOWN.PREBATTLE_INVITES)

    def kick(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        if not pPermissions.canKick():
            LOG_ERROR('Player can not can another players', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'kick', ctx.getPlayerID())

    def setVehicle(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        if not pPermissions.canSetVehicle():
            LOG_ERROR('Player can not set vehicle', pPermissions)
            if callback:
                callback(False)
            else:
                return
        if ctx.getVehTypeCD() or ctx.getVehInvID():
            self._setVehicle(ctx, callback=callback)
        else:
            self._clearVehicle(ctx, callback=callback)

    def setPlayerReady(self, ctx, callback=None):
        isReady = ctx.isReady()
        pInfo = self.getPlayerInfo()
        if isReady and self._isParentControlActivated(callback=callback):
            return
        if not pInfo.isInSlot:
            LOG_ERROR('Player is not in slot', ctx)
            if callback:
                callback(False)
            else:
                return
        if pInfo.isReady is isReady:
            LOG_DEBUG('Player already ready', ctx)
            if callback:
                callback(True)
            else:
                return
        if not self.isVehicleReadyToBattle():
            LOG_DEBUG('Vehicle is not ready to battle', ctx)
            if callback:
                callback(False)
            else:
                return
        if isReady:
            vehInfo = self.getVehicleInfo()
            g_currentVehicle.selectVehicle(vehInfo.vehInvID)
        if self._isInCoolDown(settings.REQUEST_TYPE.SET_PLAYER_STATE):
            return
        pPermissions = self.getPermissions()
        if not pPermissions.canSetReady():
            LOG_ERROR('Player can not set ready state', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'setReady', isReady)
        info.setRequestCoolDown(settings.REQUEST_TYPE.SET_PLAYER_STATE)

    def closeSlot(self, ctx, callback=None):
        slotIdx = ctx.getSlotIdx()
        if slotIdx not in settings.PLAYERS_SLOTS_RANGE:
            LOG_ERROR('Index of slot is invalid', ctx)
            if callback:
                callback(False)
            else:
                return
        if not 1 << slotIdx & settings.UNIT_CLOSED_SLOTS_MASK:
            LOG_ERROR('Player can closed slots 5, 6 only', ctx)
            if callback:
                callback(False)
            else:
                return
        isClosed = ctx.isClosed()
        slotState = self.getSlotState(slotIdx)
        if isClosed:
            if slotState.isClosed:
                LOG_DEBUG('Slot already is closed', ctx)
                if callback:
                    callback(True)
                else:
                    return
            if not slotState.isFree:
                LOG_ERROR('Player can close a free slot', ctx)
                if callback:
                    callback(False)
                else:
                    return
        elif not slotState.isClosed:
            LOG_DEBUG('Slot already is opened', ctx)
            if callback:
                callback(True)
            else:
                return
        pPermissions = self.getPermissions()
        if not pPermissions.canChangeClosedSlots():
            LOG_ERROR('Player can not change closed slots', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'closeSlot', slotIdx, isClosed, unitIdx=ctx.getUnitIdx())

    def changeOpened(self, ctx, callback=None):
        isOpened = self.getState().isOpened()
        if isOpened is ctx.isOpened():
            LOG_DEBUG('Unit already is opened/closed', ctx)
            if callback:
                callback(True)
            else:
                return
        if self._isInCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE):
            return
        pPermissions = self.getPermissions()
        if not pPermissions.canChangeUnitState():
            LOG_ERROR('Player can not change unit state', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'openUnit', isOpen=ctx.isOpened(), unitIdx=ctx.getUnitIdx())
        info.setRequestCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE)

    def changeComment(self, ctx, callback=None):
        _, unit = self.getUnit()
        if not ctx.isCommentChanged(unit):
            if callback:
                callback(False)
            else:
                return
        if self._isInCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE):
            return
        pPermissions = self.getPermissions()
        if not pPermissions.canChangeComment():
            LOG_ERROR('Player can not change comment', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'setComment', ctx.getComment(), unitIdx=ctx.getUnitIdx())
        info.setRequestCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE)

    def lock(self, ctx, callback=None):
        isLocked = self.getState().isLocked()
        if isLocked is ctx.isLocked():
            LOG_DEBUG('Unit already is locked/unlocked', ctx)
            if callback:
                callback(True)
            else:
                return
        if self._isInCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE):
            return
        pPermissions = self.getPermissions()
        if not pPermissions.canChangeUnitState():
            LOG_ERROR('Player can not change unit state', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'lockUnit', isLocked=ctx.isLocked(), unitIdx=ctx.getUnitIdx())
        info.setRequestCoolDown(settings.REQUEST_TYPE.CHANGE_UNIT_STATE)

    def setRostersSlots(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        if not pPermissions.canChangeRosters():
            LOG_ERROR('Player can not change rosters', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'setAllRosterSlots', ctx.getRosterSlots(), unitIdx=ctx.getUnitIdx())

    def doAutoSearch(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        if not pPermissions.canInvokeAutoSearch():
            LOG_ERROR('Player can not start/stop auto search', pPermissions)
            if callback:
                callback(False)
            else:
                return
        state = self.getState()
        if ctx.isRequestToStart():
            if self._isParentControlActivated(callback=callback):
                return
            if state.isInSearch():
                LOG_DEBUG('Unit already started auto search')
                if callback:
                    callback(True)
                else:
                    return
            if not self.isVehicleReadyToBattle():
                LOG_ERROR('Vehicle is not ready to battle', ctx)
                if callback:
                    callback(False)
                else:
                    return
            vehInfo = self.getVehicleInfo()
            g_currentVehicle.selectVehicle(vehInfo.vehInvID)
            stats = self.getStats()
            if stats.curTotalLevel >= stats.maxTotalLevel:
                LOG_ERROR('Total level is invalid', stats)
                if callback:
                    callback(False)
                else:
                    return
            self._requestsProcessor.doRequest(ctx, 'startAutoSearch')
        elif not state.isInSearch():
            LOG_DEBUG('Unit did not start auto search')
            if callback:
                callback(True)
        else:
            self._requestsProcessor.doRequest(ctx, 'stopAutoSearch')

    def doBattleQueue(self, ctx, callback=None):
        pPermissions = self.getPermissions()
        state = self.getState()
        if ctx.isRequestToStart():
            if self._isParentControlActivated(callback=callback):
                return
            if not pPermissions.canStartBattleQueue():
                LOG_ERROR('Player can not start battle queue', pPermissions)
                if callback:
                    callback(False)
                else:
                    return
            if state.isInQueue():
                LOG_DEBUG('Unit already started battle queue')
                if callback:
                    callback(True)
                else:
                    return
            if not state.isReady():
                LOG_DEBUG('team have player who status is "not ready"', ctx)
                if callback:
                    callback(False)
                else:
                    return
            if not self.isVehicleReadyToBattle():
                LOG_ERROR('Vehicle is not ready to battle', ctx)
                if callback:
                    callback(False)
                else:
                    return
            vehInfo = self.getVehicleInfo()
            g_currentVehicle.selectVehicle(vehInfo.vehInvID)
            stats = self.getStats()
            if stats.curTotalLevel > stats.maxTotalLevel:
                LOG_ERROR('Total level is invalid', stats)
                if callback:
                    callback(False)
                else:
                    return
            self._requestsProcessor.doRequest(ctx, 'startBattle')
        else:
            if not pPermissions.canStopBattleQueue():
                LOG_ERROR('Player can not stop battle queue', pPermissions)
                if callback:
                    callback(False)
                else:
                    return
            if not state.isInQueue():
                LOG_DEBUG('Unit did not start battle queue')
                if callback:
                    callback(True)
            else:
                self._requestsProcessor.doRequest(ctx, 'stopBattle')

    def reset(self):
        state = self.getState()
        if self.isCreator() and state.isInSearch():
            self._requestsProcessor.doRawRequest('stopAutoSearch')
        elif not state.isInIdle() and self.getPlayerInfo().isReady:
            self._requestsProcessor.doRawRequest('setReady', False)

    def doAction(self, action=None, dispatcher=None):
        if self.isCreator():
            stats = self.getStats()
            if stats.freeSlotsCount > 0:
                if self._isParentControlActivated():
                    return

                def callback(result):
                    if result:
                        ctx = context.AutoSearchUnitCtx('prebattle/auto_search')
                        LOG_DEBUG('Unit request', ctx)
                        self.doAutoSearch(ctx)
                    elif self.getState().isDevMode():
                        DialogsInterface.showDialog(I18nConfirmDialogMeta('cyberSport/startBattle'), lambda result: self.doBattleQueue(context.BattleQueueUnitCtx('prebattle/battle_queue')) if result else None)

                DialogsInterface.showDialog(I18nConfirmDialogMeta('cyberSport/autoSearch'), callback)
            else:
                ctx = context.BattleQueueUnitCtx('prebattle/battle_queue')
                LOG_DEBUG('Unit request', ctx)
                self.doBattleQueue(ctx)
        else:
            isReady = not self.getPlayerInfo().isReady
            if isReady:
                waitingID = 'prebattle/player_ready'
            else:
                waitingID = 'prebattle/player_not_ready'
            ctx = context.SetReadyUnitCtx(isReady, waitingID)
            LOG_DEBUG('Unit request', ctx)
            self.setPlayerReady(ctx)
        return True

    def unit_onUnitStateChanged(self, prevState, nextState):
        _, unit = self.getUnit()
        isReady = unit.arePlayersReady(ignored=[settings.CREATOR_SLOT_INDEX])
        state = info.UnitState(nextState, prevState, isReady)
        if state.isInIdle():
            timeLeftInIdle = self._getTimeLeftInIdle()
            events_dispatcher.setUnitProgressInCarousel(True)
        else:
            timeLeftInIdle = 0
            events_dispatcher.setUnitProgressInCarousel(False)
        LOG_DEBUG('onUnitStateChanged', state, timeLeftInIdle)
        for listener in self._listeners:
            listener.onUnitStateChanged(state, timeLeftInIdle)

        events_dispatcher.updateUI()

    def unit_onUnitVehicleChanged(self, dbID, vehInvID, vehTypeCD):
        if vehTypeCD:
            _, nationID, itemID = core_vehicles.parseIntCompactDescr(vehTypeCD)
            vehLevel = core_vehicles.g_cache.vehicle(nationID, itemID).level
        else:
            vehLevel = 0
        vInfo = info.VehicleInfo(vehInvID, vehTypeCD, vehLevel)
        LOG_DEBUG('onUnitVehicleChanged', dbID, vInfo)
        if dbID == account_helpers.getPlayerDatabaseID() and not vInfo.isEmpty():
            vehicle = g_itemsCache.items.getItemByCD(vInfo.vehTypeCD)
            if vehicle is not None:
                g_currentVehicle.selectVehicle(vehicle.invID)
        for listener in self._listeners:
            listener.onUnitVehicleChanged(dbID, vInfo)

        events_dispatcher.updateUI()
        return

    def unit_onUnitReadyMaskChanged(self, prevMask, nextMask):
        unitIdx, unit = self.getUnit()
        isReadyInSlot = unit.isPlayerReadyInSlot
        members = unit.getMembers()
        players = unit.getPlayers()
        diff = []
        for slotIdx in settings.ALL_SLOTS_RANGE:
            prevValue = isReadyInSlot(slotIdx, mask=prevMask)
            nextValue = isReadyInSlot(slotIdx, mask=nextMask)
            if prevValue is not nextValue:
                if slotIdx not in members:
                    continue
                dbID = members[slotIdx]['playerID']
                data = players.get(dbID, {})
                pInfo = info.PlayerUnitInfo(dbID, unitIdx, unit, isReady=nextValue, isInSlot=True, slotIdx=slotIdx, **data)
                diff.append(pInfo)

        LOG_DEBUG('onUnitPlayerStateChanged', diff)
        for listener in self._listeners:
            for pInfo in diff:
                listener.onUnitPlayerStateChanged(pInfo)

        events_dispatcher.updateUI()

    def unit_onUnitPlayerRoleChanged(self, playerID, prevRoleFlags, nextRoleFlags):
        pInfo = self.getPlayerInfo(dbID=playerID)
        pPermissions = self.getPermissions(dbID=playerID)
        diff = prevRoleFlags ^ nextRoleFlags
        isOnlineChanged = diff & UNIT_ROLE.OFFLINE > 0
        isCreatorChanged = diff & UNIT_ROLE.COMMANDER_UPDATES > 0
        inArenaChanged = diff & UNIT_ROLE.IN_ARENA > 0
        LOG_DEBUG('onUnitPlayerRolesChanged', pInfo, pPermissions)
        for listener in self._listeners:
            if isOnlineChanged:
                listener.onUnitPlayerOnlineStatusChanged(pInfo)
            if isCreatorChanged:
                listener.onUnitPlayerBecomeCreator(pInfo)
            if inArenaChanged:
                listener.onUnitPlayerEnterOrLeaveArena(pInfo)
            else:
                listener.onUnitPlayerRolesChanged(pInfo, pPermissions)

        events_dispatcher.updateUI()

    def unit_onUnitPlayerAdded(self, playerID, playerData):
        unitIdx, unit = self.getUnit()
        pInfo = self._buildPlayerInfo(unitIdx, unit, playerID, unit.getPlayerSlotIdx(playerID), playerData)
        self._invokeListeners('onUnitPlayerAdded', pInfo)

    def unit_onUnitPlayerInfoChanged(self, playerID, playerData):
        unitIdx, unit = self.getUnit()
        pInfo = self._buildPlayerInfo(unitIdx, unit, playerID, unit.getPlayerSlotIdx(playerID), playerData)
        self._invokeListeners('onUnitPlayerInfoChanged', pInfo)

    def unit_onUnitPlayerRemoved(self, playerID, playerData):
        unitIdx, unit = self.getUnit()
        pInfo = self._buildPlayerInfo(unitIdx, unit, playerID, -1, playerData)
        self._invokeListeners('onUnitPlayerRemoved', pInfo)

    def unit_onUnitSettingChanged(self, opCode, value):
        self._invokeListeners('onUnitSettingChanged', opCode, value)

    def unit_onUnitRosterChanged(self):
        self._vehiclesWatcher.validate()
        self._invokeListeners('onUnitRosterChanged')

    def unit_onUnitMembersListChanged(self):
        self._invokeListeners('onUnitMembersListChanged')
        events_dispatcher.updateUI()

    def unit_onUnitPlayersListChanged(self):
        self._invokeListeners('onUnitPlayersListChanged')

    def unit_onUnitPlayerVehDictChanged(self, playerID):
        unitIdx, unit = self.getUnit()
        pInfo = self._buildPlayerInfo(unitIdx, unit, playerID, unit.getPlayerSlotIdx(playerID), unit.getPlayer(playerID))
        self._invokeListeners('onUnitPlayerVehDictChanged', pInfo)

    def _addClientUnitListeners(self):
        unit = prb_control.getUnit(self.getUnitIdx())
        unit.onUnitStateChanged += self.unit_onUnitStateChanged
        unit.onUnitReadyMaskChanged += self.unit_onUnitReadyMaskChanged
        unit.onUnitVehicleChanged += self.unit_onUnitVehicleChanged
        unit.onUnitSettingChanged += self.unit_onUnitSettingChanged
        unit.onUnitPlayerRoleChanged += self.unit_onUnitPlayerRoleChanged
        unit.onUnitMembersListChanged += self.unit_onUnitMembersListChanged
        unit.onUnitPlayersListChanged += self.unit_onUnitPlayersListChanged
        unit.onUnitRosterChanged += self.unit_onUnitRosterChanged
        unit.onUnitPlayerVehDictChanged += self.unit_onUnitPlayerVehDictChanged
        unit.onUnitPlayerAdded += self.unit_onUnitPlayerAdded
        unit.onUnitPlayerRemoved += self.unit_onUnitPlayerRemoved
        unit.onUnitPlayerInfoChanged += self.unit_onUnitPlayerInfoChanged

    def _removeClientUnitListeners(self):
        unit = prb_control.getUnit(self.getUnitIdx(), safe=True)
        if unit:
            unit.onUnitStateChanged -= self.unit_onUnitStateChanged
            unit.onUnitReadyMaskChanged -= self.unit_onUnitReadyMaskChanged
            unit.onUnitVehicleChanged -= self.unit_onUnitVehicleChanged
            unit.onUnitSettingChanged -= self.unit_onUnitSettingChanged
            unit.onUnitPlayerRoleChanged -= self.unit_onUnitPlayerRoleChanged
            unit.onUnitMembersListChanged -= self.unit_onUnitMembersListChanged
            unit.onUnitPlayersListChanged -= self.unit_onUnitPlayersListChanged
            unit.onUnitRosterChanged -= self.unit_onUnitRosterChanged
            unit.onUnitPlayerVehDictChanged -= self.unit_onUnitPlayerVehDictChanged
            unit.onUnitPlayerAdded -= self.unit_onUnitPlayerAdded
            unit.onUnitPlayerRemoved -= self.unit_onUnitPlayerRemoved
            unit.onUnitPlayerInfoChanged -= self.unit_onUnitPlayerInfoChanged

    def _invokeListeners(self, event, *args, **kwargs):
        LOG_DEBUG(event, args, kwargs)
        for listener in self._listeners:
            notifier = getattr(listener, event)
            if notifier and callable(notifier):
                notifier(*args, **kwargs)
            else:
                LOG_ERROR('Listener method not found', listener, event)

    def _unassign(self, ctx, callback=None):
        slotIdx = ctx.getSlotIdx()
        dbID = ctx.getPlayerID()
        pPermissions = self.getPermissions()
        if not pPermissions.canAssignToSlot(dbID):
            LOG_ERROR('Player can not unassign from slot', pPermissions)
            if callback:
                callback(False)
            else:
                return
        if slotIdx == settings.CREATOR_SLOT_INDEX:
            LOG_ERROR('In first slot can be creator only')
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'unassign', dbID, self.getUnitIdx())

    def _assign(self, ctx, callback=None):
        slotIdx = ctx.getSlotIdx()
        dbID = ctx.getPlayerID()
        pPermissions = self.getPermissions()
        if not pPermissions.canAssignToSlot(dbID):
            LOG_ERROR('Player can not assign to slot', pPermissions)
            if callback:
                callback(False)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'assign', dbID, slotIdx, unitIdx=ctx.getUnitIdx())

    def _reassign(self, ctx, callback=None):
        slotIdx = ctx.getSlotIdx()
        dbID = ctx.getPlayerID()
        unitIdx = self.getUnitIdx()
        pPermissions = self.getPermissions()
        if pPermissions.canReassignToSlot():
            self._requestsProcessor.doRequest(ctx, 'reassign', dbID, slotIdx, unitIdx)
        elif pPermissions.canAssignToSlot(dbID):
            self._requestsProcessor.doRequest(ctx, 'assign', dbID, slotIdx, unitIdx=unitIdx)
        else:
            LOG_ERROR('Player can not (re)assign to slot', pPermissions)
            if callback:
                callback(False)

    def _setVehicle(self, ctx, callback=None):
        vehTypeCD = ctx.getVehTypeCD()
        vehInvID = ctx.getVehInvID()
        invVehs = g_itemsCache.items.getVehicles(REQ_CRITERIA.INVENTORY)
        if vehInvID:
            invMap = invVehs.inventoryMap()
            if vehInvID not in invMap.keys():
                LOG_ERROR('Vehicle is not in inventory', ctx)
                if callback:
                    callback(False)
                else:
                    return
        elif vehTypeCD:
            if vehTypeCD not in invVehs:
                LOG_ERROR('Vehicle is not in inventory', ctx)
                if callback:
                    callback(False)
                else:
                    return
            vehicle = invVehs[vehTypeCD]
            vehInvID = vehicle.inventoryID
        else:
            LOG_ERROR('Context is invalid', ctx)
            if callback:
                callback(False)
            else:
                return
        vInfo = self.getVehicleInfo()
        if vInfo.vehInvID == vehInvID:
            LOG_DEBUG('Player already selected vehicle', ctx)
            if callback:
                callback(True)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'setVehicle', vehInvID)

    def _clearVehicle(self, ctx, callback=None):
        vInfo = self.getVehicleInfo()
        if not vInfo.vehInvID:
            LOG_DEBUG('There is not vehicle in slot', ctx)
            if callback:
                callback(True)
            else:
                return
        self._requestsProcessor.doRequest(ctx, 'setVehicle', INV_ID_CLEAR_VEHICLE)

    def _getTimeLeftInIdle(self):
        _, unit = self.getUnit()
        result = 0
        if unit:
            timestamp = unit.getModalTimestamp()
            if timestamp:
                result = max(0, int(time.time() - time_utils.makeLocalServerTime(timestamp)))
        return result

    def _isInCoolDown(self, requestType, callback=None):
        if info.isRequestInCoolDown(requestType):
            SystemMessages.pushMessage(messages.getRequestInCoolDownMessage(requestType), type=SystemMessages.SM_TYPE.Error)
            if callback:
                callback(False)
            else:
                return True
        return False