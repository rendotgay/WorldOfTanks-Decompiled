# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/CyberSportUnitView.py
# Compiled at: 2014-01-24 04:43:10
from CurrentVehicle import g_currentVehicle
from UnitBase import UNIT_SLOT, UNIT_OP
import account_helpers
from adisp import process
from debug_utils import LOG_DEBUG
from gui import DialogsInterface
from gui.Scaleform.daapi.view.lobby.cyberSport import cyber_sport_dps
from gui.Scaleform.daapi.view.lobby.cyberSport import vo_conterters
from gui.Scaleform.daapi.view.lobby.cyberSport.vo_conterters import makeVehicleVO
from gui.Scaleform.daapi.view.meta.CyberSportUnitMeta import CyberSportUnitMeta
from gui.Scaleform.framework import ViewTypes, AppRef
from gui.Scaleform.framework.managers.containers import POP_UP_CRITERIA
from gui.Scaleform.genConsts.CYBER_SPORT_ALIASES import CYBER_SPORT_ALIASES
from gui.Scaleform.locale.CYBERSPORT import CYBERSPORT
from gui.prb_control import context, settings
from gui.prb_control.info import getRequestCoolDown
from gui.prb_control.prb_helpers import UnitListener
from gui.prb_control.settings import FUNCTIONAL_EXIT, REQUEST_TYPE
from gui.shared import events, EVENT_BUS_SCOPE, g_itemsCache, REQ_CRITERIA
from gui.Scaleform.daapi.view.lobby.prb_windows.sf_settings import PRB_WINDOW_VIEW_ALIAS
from messenger.proto.events import g_messengerEvents
__author__ = 'd_dichkovsky'

class CyberSportUnitView(CyberSportUnitMeta, UnitListener, AppRef):

    def __init__(self):
        super(CyberSportUnitView, self).__init__()
        self._candidatesDP = None
        return

    @process
    def requestToAssign(self, pID, slotIdx):
        yield self.prbDispatcher.sendUnitRequest(context.AssignUnitCtx(pID, slotIdx, 'prebattle/assign'))

    @process
    def requestToUnassign(self, pID):
        yield self.prbDispatcher.sendUnitRequest(context.AssignUnitCtx(pID, UNIT_SLOT.REMOVE, 'prebattle/assign'))

    @process
    def requestToCloseSlot(self, slotIdx):
        slotState = self.unitFunctional.getSlotState(slotIdx)
        yield self.prbDispatcher.sendUnitRequest(context.CloseSlotCtx(slotIdx, not slotState.isClosed, 'prebattle/change_settings'))

    @process
    def requestToKickUser(self, databaseID):
        yield self.prbDispatcher.sendUnitRequest(context.KickPlayerCtx(databaseID, 'prebattle/kick'))

    @process
    def requestToLock(self, isLocked):
        yield self.prbDispatcher.sendUnitRequest(context.LockUnitCtx(isLocked, 'prebattle/change_settings'))

    @process
    def requestToOpen(self, isOpened):
        yield self.prbDispatcher.sendUnitRequest(context.ChangeOpenedUnitCtx(isOpened, 'prebattle/change_settings'))

    @process
    def requestToChangeComment(self, comment):
        yield self.prbDispatcher.sendUnitRequest(context.ChangeCommentUnitCtx(comment, 'prebattle/change_settings'))

    @process
    def requestToUpdateRoster(self, data):
        c = context.SetRostersSlotsCtx('prebattle/change_settings')
        for i in range(0, len(data)):
            c.addRosterSlot(i * 2, self.__getRosterSlotCtx(data[i][0]))
            c.addRosterSlot(i * 2 + 1, self.__getRosterSlotCtx(data[i][1]))

        yield self.prbDispatcher.sendUnitRequest(c)

    def onUnitStateChanged(self, unitState, timeLeft):
        functional = self.unitFunctional
        pInfo = functional.getPlayerInfo()
        isCreator = pInfo.isCreator()
        if unitState.isLockedStateChanged():
            vehGetter = pInfo.getVehiclesToSlot
            slotGetter = functional.getSlotState
            slotLabels = map(lambda idx: vo_conterters.makeSlotLabel(unitState, slotGetter(idx), isCreator, len(vehGetter(idx))), settings.ALL_SLOTS_RANGE)
            self.as_lockUnitS(unitState.isLocked(), slotLabels)
        if isCreator and unitState.isOpenedStateChanged():
            self.as_setOpenedS(unitState.isOpened(), vo_conterters.makeUnitStateLabel(unitState))
        self.__setActionButtonState()

    def onUnitSettingChanged(self, opCode, value):
        if opCode == UNIT_OP.SET_COMMENT:
            self.as_setCommentS(value)
        elif opCode in [UNIT_OP.CLOSE_SLOT, UNIT_OP.OPEN_SLOT]:
            functional = self.unitFunctional
            unitStats = functional.getStats()
            unitState = functional.getState()
            slotState = functional.getSlotState(value)
            pInfo = functional.getPlayerInfo()
            canAssign, vehicles = pInfo.canAssignToSlot(value)
            vehCount = len(vehicles)
            slotLabel = vo_conterters.makeSlotLabel(unitState, slotState, pInfo.isCreator(), vehCount)
            if opCode == UNIT_OP.CLOSE_SLOT:
                self.as_closeSlotS(value, settings.UNIT_CLOSED_SLOT_COST, slotLabel)
            else:
                self.as_openSlotS(value, canAssign, slotLabel, vehCount)
            self.as_setTotalLabelS(*vo_conterters.makeTotalLevelLabel(unitStats))
            self.__setActionButtonState()

    def onUnitPlayersListChanged(self):
        self._candidatesDP.rebuild(self.unitFunctional.getCandidates())

    def onUnitPlayerInfoChanged(self, pInfo):
        if pInfo.isInSlot:
            self.__updateMembersData()
        else:
            self._candidatesDP.rebuild(self.unitFunctional.getCandidates())

    def onUnitPlayerStateChanged(self, pInfo):
        self.__setMemberStatus(pInfo)
        if pInfo.isCurrentPlayer() or self.unitFunctional.isCreator():
            self.__setActionButtonState()

    def onUnitPlayerRolesChanged(self, pInfo, pPermissions):
        if pInfo.isCurrentPlayer():
            self.__setActionButtonState()

    def onUnitPlayerOnlineStatusChanged(self, pInfo):
        if pInfo.isInSlot:
            self.as_setMemberOfflineS(pInfo.slotIdx, pInfo.isOffline())
        elif self._candidatesDP:
            self._candidatesDP.setOnline(pInfo)

    def onUnitPlayerEnterOrLeaveArena(self, pInfo):
        self.__setMemberStatus(pInfo)

    def onUnitPlayerBecomeCreator(self, pInfo):
        self.__updateUnitData()

    def onUnitRejoin(self):
        self.__updateUnitData()

    def onUnitVehicleChanged(self, dbID, vInfo):
        functional = self.unitFunctional
        pInfo = functional.getPlayerInfo(dbID=dbID)
        if pInfo.isInSlot:
            slotIdx = pInfo.slotIdx
            if not vInfo.isEmpty():
                vehicleVO = makeVehicleVO(g_itemsCache.items.getItemByCD(vInfo.vehTypeCD))
                slotCost = vInfo.vehLevel
            else:
                slotState = functional.getSlotState(slotIdx)
                vehicleVO = None
                if slotState.isClosed:
                    slotCost = settings.UNIT_CLOSED_SLOT_COST
                else:
                    slotCost = 0
            self.as_setMemberVehicleS(slotIdx, slotCost, vehicleVO)
            self.as_setTotalLabelS(*vo_conterters.makeTotalLevelLabel(functional.getStats()))
        if pInfo.isCreator() or pInfo.isCurrentPlayer():
            self.__setActionButtonState()
        return

    def onUnitPlayerVehDictChanged(self, pInfo):
        if pInfo.isCurrentPlayer() or self.unitFunctional.isCreator():
            self.__updateUnitData()
            self.__setActionButtonState()

    def onUnitMembersListChanged(self):
        functional = self.unitFunctional
        if self._candidatesDP:
            self._candidatesDP.rebuild(functional.getCandidates())
        self.__updateMembersData()
        self.__setActionButtonState()
        self.as_setTotalLabelS(*vo_conterters.makeTotalLevelLabel(functional.getStats()))

    def onUnitRosterChanged(self):
        self.__updateMembersData()

    def isPlayerInUnit(self, databaseID):
        result = False
        players = self.unitFunctional.getPlayers()
        for dbId, playerInfo in players.iteritems():
            if dbId == databaseID:
                result = True
                break

        return result

    def isPlayerInSlot(self, databaseID):
        result = False
        players = self.unitFunctional.getPlayers()
        for dbId, playerInfo in players.iteritems():
            if dbId == databaseID:
                result = playerInfo.isInSlot
                break

        return result

    def startListening(self):
        self.startUnitListening()
        g_currentVehicle.onChanged += self.__handleCurrentVehicleChanged

    def stopListening(self):
        self.stopUnitListening()
        g_currentVehicle.onChanged -= self.__handleCurrentVehicleChanged

    def onSlotsHighlihgtingNeed(self, databaseID):
        availableSlots = list(self.unitFunctional.getPlayerInfo(databaseID).getAvailableSlots(True))
        self.as_highlightSlotsS(availableSlots)
        return availableSlots

    def assignSlotRequest(self, slotIndex, playerId):
        if playerId == -1:
            if self.unitFunctional.getPlayerInfo().isCreator():
                LOG_DEBUG('Request to assign is ignored. Creator can not move to another slots')
                return
            playerId = account_helpers.getPlayerDatabaseID()
        elif not self.isPlayerInUnit(playerId):
            return
        self.requestToAssign(playerId, slotIndex)

    def leaveSlotRequest(self, playerId):
        if self.isPlayerInSlot(playerId):
            self.requestToUnassign(playerId)

    def toggleFreezeRequest(self):
        self.requestToLock(not self.unitFunctional.getState().isLocked())

    def toggleStatusRequest(self):
        self.requestToOpen(not self.unitFunctional.getState().isOpened())

    def chooseVehicleRequest(self):
        playerInfo = self.unitFunctional.getPlayerInfo()
        slotIdx = playerInfo.slotIdx
        vehicles = playerInfo.getSlotsToVehicles(True).get(slotIdx)
        if vehicles is not None:
            vehicles = g_itemsCache.items.getVehicles(REQ_CRITERIA.VEHICLE.SPECIFIC_BY_CD(vehicles))
        self.fireEvent(events.ShowViewEvent(events.ShowWindowEvent.SHOW_VEHICLE_SELECTOR_WINDOW, {'isMultiSelect': False,
         'vehicles': vehicles,
         'infoText': CYBERSPORT.WINDOW_VEHICLESELECTOR_INFO_UNIT,
         'section': 'cs_unit_view_vehicle'}), scope=EVENT_BUS_SCOPE.LOBBY)
        return

    def showSettingsRoster(self, slots):
        container = self.app.containerManager.getContainer(ViewTypes.TOP_WINDOW)
        window = container.getView(criteria={POP_UP_CRITERIA.VIEW_ALIAS: CYBER_SPORT_ALIASES.ROSTER_SLOT_SETTINGS_WINDOW_PY})
        if window is not None:
            window.updateSlots(slots)
        else:
            self.fireEvent(events.ShowViewEvent(events.ShowWindowEvent.SHOW_ROSTER_SLOT_SETTINGS_WINDOW, ctx={'settings': slots,
             'section': 'cs_unit_view_settings'}), scope=EVENT_BUS_SCOPE.LOBBY)
        return

    def cancelRosterSlotsSettings(self):
        self.__destroyAnotherWind(ViewTypes.TOP_WINDOW, CYBER_SPORT_ALIASES.ROSTER_SLOT_SETTINGS_WINDOW_PY)

    def resultRosterSlotsSettings(self, value):
        self.requestToUpdateRoster(value)
        self.__destroyAnotherWind(ViewTypes.TOP_WINDOW, CYBER_SPORT_ALIASES.ROSTER_SLOT_SETTINGS_WINDOW_PY)

    def inviteFriendRequest(self):
        self.fireEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_SEND_INVITES_WINDOW, {'prbName': 'unit'}), scope=EVENT_BUS_SCOPE.LOBBY)

    def toggleReadyStateRequest(self):
        self.unitFunctional.doAction()

    def lockSlotRequest(self, slotIndex):
        self.requestToCloseSlot(slotIndex)

    def ignoreUserRequest(self, databaseID):
        playerInfo = self.unitFunctional.getPlayerInfo()
        if playerInfo.isCreator():
            self.requestToKickUser(databaseID)

    def editDescriptionRequest(self, description):
        LOG_DEBUG('EDIT DESCRIPTION: ', description)
        self.requestToChangeComment(description)

    def showFAQWindow(self):
        self.fireEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_FAQ_WINDOW), scope=EVENT_BUS_SCOPE.LOBBY)

    def setData(self, initialData):
        LOG_DEBUG('CyberSportUnitView.setItemId passed team id is:', initialData)

    @process
    def canBeClosed(self, callback):
        isConfirmed = yield DialogsInterface.showDialog(self.unitFunctional.getConfirmDialogMeta())
        if isConfirmed:
            isConfirmed = yield self.prbDispatcher.leave(context.LeaveUnitCtx(waitingID='prebattle/leave', funcExit=FUNCTIONAL_EXIT.INTRO_UNIT))
        callback(isConfirmed)

    def _populate(self):
        super(CyberSportUnitView, self)._populate()
        self.startListening()
        self.addListener(events.CSVehicleSelectEvent.VEHICLE_SELECTED, self.__onVehicleSelect)
        self.addListener(events.CSRosterSlotSettingsWindow.APPLY_SLOT_SETTINGS, self.__applyRosterSettings)
        self.addListener(events.CoolDownEvent.PREBATTLE, self.__handleSetPrebattleCoolDown, scope=EVENT_BUS_SCOPE.LOBBY)
        self._candidatesDP = cyber_sport_dps.CandidatesDataProvider()
        self._candidatesDP.init(self.as_getCandidatesDPS(), self.unitFunctional.getCandidates())
        self.__updateUnitData()
        self.__setActionButtonState()
        self.__checkCoolDowns()
        g_messengerEvents.users.onUserRosterChanged += self._onUserRosterChanged

    def _onUserRosterChanged(self, _, user):
        self.__updateUnitData()
        if self._candidatesDP and self._candidatesDP.hasCandidate(user.getID()):
            self._candidatesDP.rebuild(self.unitFunctional.getCandidates())

    def _dispose(self):
        g_messengerEvents.users.onUserRosterChanged -= self._onUserRosterChanged
        self.__destroyAnotherWind(ViewTypes.TOP_WINDOW, CYBER_SPORT_ALIASES.ROSTER_SLOT_SETTINGS_WINDOW_PY)
        self._closeSendInvitesWindow()
        HideEvent = events.HideWindowEvent
        self.fireEvent(HideEvent(HideEvent.HIDE_VEHICLE_SELECTOR_WINDOW))
        self.removeListener(events.CSVehicleSelectEvent.VEHICLE_SELECTED, self.__onVehicleSelect)
        self.removeListener(events.CSRosterSlotSettingsWindow.APPLY_SLOT_SETTINGS, self.__applyRosterSettings)
        self.removeListener(events.CoolDownEvent.PREBATTLE, self.__handleSetPrebattleCoolDown, scope=EVENT_BUS_SCOPE.LOBBY)
        if self._candidatesDP is not None:
            self._candidatesDP.fini()
            self._candidatesDP = None
        self.stopListening()
        super(CyberSportUnitView, self)._dispose()
        return

    def _closeSendInvitesWindow(self):
        self.__destroyAnotherWind(ViewTypes.WINDOW, PRB_WINDOW_VIEW_ALIAS.SEND_INVITES_WINDOW)

    def __applyRosterSettings(self, event):
        self.as_updateSlotSettingsS(event.ctx)

    def __destroyAnotherWind(self, container, alias):
        container = self.app.containerManager.getContainer(container)
        if container is not None:
            window = container.getView(criteria={POP_UP_CRITERIA.VIEW_ALIAS: alias})
            if window is not None:
                window.destroy()
        return

    def __updateUnitData(self):
        functional = self.unitFunctional
        data = vo_conterters.makeUnitVO(functional, unitIdx=functional.getUnitIdx(), app=self.app)
        self.as_updateUnitS(data)

    def __updateMembersData(self):
        functional = self.unitFunctional
        self.as_setMembersS(*vo_conterters.makeSlotsVOs(functional, functional.getUnitIdx(), app=self.app))
        self.__setActionButtonState()

    def __setMemberStatus(self, pInfo):
        if pInfo.isInSlot:
            slotIdx = pInfo.slotIdx
            slotState = self.unitFunctional.getSlotState(slotIdx)
            self.as_setMemberStatusS(slotIdx, vo_conterters.getPlayerStatus(slotState, pInfo))

    def __setActionButtonState(self):
        self.as_setActionButtonStateS(vo_conterters.makeActionButtonVO(self.unitFunctional))

    @process
    def __onVehicleSelect(self, event):
        items = event.ctx
        if len(items):
            yield self.prbDispatcher.sendUnitRequest(context.SetVehicleUnitCtx(vTypeCD=items[0], waitingID='prebattle/change_settings'))
        else:
            yield lambda : 0

    def __getRosterSlotCtx(self, item):
        if item is None:
            return context.RosterSlotCtx()
        elif type(item) == long:
            return context.RosterSlotCtx(item)
        else:
            levels = settings.UNIT_VEHICLES_LEVELS_RANGE
            if len(item.vLevelRange) == 2:
                i0 = int(item.vLevelRange[0])
                i1 = int(item.vLevelRange[1])
                levels = (i0, i1) if i0 != i1 else i0
            elif len(item.vLevelRange) == 1:
                levels = int(item.vLevelRange[0])
            return context.RosterSlotCtx(nationNames=item.nationIDRange, levels=levels, vehClassNames=item.vTypeRange)
            return

    def __checkCoolDowns(self):
        coolDown = getRequestCoolDown(REQUEST_TYPE.SET_PLAYER_STATE)
        if coolDown > 0:
            self.as_setCoolDownForReadyButtonS(coolDown)
        coolDown = getRequestCoolDown(REQUEST_TYPE.CHANGE_UNIT_STATE)
        if coolDown > 0:
            self.as_setChangeStateCoolDownS(coolDown)

    def __handleCurrentVehicleChanged(self):
        self.__setActionButtonState()

    def __handleSetPrebattleCoolDown(self, event):
        requestID = event.requestID
        if requestID is REQUEST_TYPE.SET_PLAYER_STATE:
            self.as_setCoolDownForReadyButtonS(event.coolDown)
        elif requestID is REQUEST_TYPE.CHANGE_UNIT_STATE:
            self.as_setChangeStateCoolDownS(event.coolDown)