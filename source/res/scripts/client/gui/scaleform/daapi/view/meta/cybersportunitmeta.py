# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/meta/CyberSportUnitMeta.py
# Compiled at: 2013-10-28 04:28:09
from gui.Scaleform.daapi.view.lobby.cyberSport.CyberSportBaseView import CyberSportBaseView

class CyberSportUnitMeta(CyberSportBaseView):

    def assignSlotRequest(self, slotIndex, playerId):
        self._printOverrideError('assignSlotRequest')

    def leaveSlotRequest(self, playerId):
        self._printOverrideError('leaveSlotRequest')

    def toggleFreezeRequest(self):
        self._printOverrideError('toggleFreezeRequest')

    def toggleStatusRequest(self):
        self._printOverrideError('toggleStatusRequest')

    def inviteFriendRequest(self):
        self._printOverrideError('inviteFriendRequest')

    def chooseVehicleRequest(self):
        self._printOverrideError('chooseVehicleRequest')

    def showSettingsRoster(self, vaue):
        self._printOverrideError('showSettingsRoster')

    def resultRosterSlotsSettings(self, value):
        self._printOverrideError('resultRosterSlotsSettings')

    def cancelRosterSlotsSettings(self):
        self._printOverrideError('cancelRosterSlotsSettings')

    def toggleReadyStateRequest(self):
        self._printOverrideError('toggleReadyStateRequest')

    def onSlotsHighlihgtingNeed(self, databaseID):
        self._printOverrideError('onSlotsHighlihgtingNeed')

    def lockSlotRequest(self, slotIndex):
        self._printOverrideError('lockSlotRequest')

    def ignoreUserRequest(self, slotIndex):
        self._printOverrideError('ignoreUserRequest')

    def editDescriptionRequest(self, description):
        self._printOverrideError('editDescriptionRequest')

    def showFAQWindow(self):
        self._printOverrideError('showFAQWindow')

    def as_updateUnitS(self, unitData):
        return self.flashObject.as_updateUnit(unitData) if self._isDAAPIInited() else None

    def as_setActionButtonStateS(self, data):
        return self.flashObject.as_setActionButtonState(data) if self._isDAAPIInited() else None

    def as_highlightSlotsS(self, slotsIdx):
        return self.flashObject.as_highlightSlots(slotsIdx) if self._isDAAPIInited() else None

    def as_updateSlotSettingsS(self, value):
        return self.flashObject.as_updateSlotSettings(value) if self._isDAAPIInited() else None

    def as_setChangeStateCoolDownS(self, value):
        return self.flashObject.as_setChangeStateCoolDown(value) if self._isDAAPIInited() else None

    def as_setCoolDownForReadyButtonS(self, value):
        return self.flashObject.as_setCoolDownForReadyButton(value) if self._isDAAPIInited() else None

    def as_setCommentS(self, value):
        return self.flashObject.as_setComment(value) if self._isDAAPIInited() else None

    def as_closeSlotS(self, slotIdx, cost, slotsLabel):
        return self.flashObject.as_closeSlot(slotIdx, cost, slotsLabel) if self._isDAAPIInited() else None

    def as_openSlotS(self, slotIdx, canBeTaken, slotsLabel, compatibleVehiclesCount):
        return self.flashObject.as_openSlot(slotIdx, canBeTaken, slotsLabel, compatibleVehiclesCount) if self._isDAAPIInited() else None

    def as_lockUnitS(self, isLocked, slotsLabel):
        return self.flashObject.as_lockUnit(isLocked, slotsLabel) if self._isDAAPIInited() else None

    def as_setOpenedS(self, isOpened, statusLabel):
        return self.flashObject.as_setOpened(isOpened, statusLabel) if self._isDAAPIInited() else None

    def as_setMembersS(self, hasRestrictions, slots):
        return self.flashObject.as_setMembers(hasRestrictions, slots) if self._isDAAPIInited() else None

    def as_setMemberStatusS(self, slotIndex, status):
        return self.flashObject.as_setMemberStatus(slotIndex, status) if self._isDAAPIInited() else None

    def as_setMemberOfflineS(self, slotIndex, isOffline):
        return self.flashObject.as_setMemberOffline(slotIndex, isOffline) if self._isDAAPIInited() else None

    def as_setMemberVehicleS(self, slotIdx, slotCost, veh):
        return self.flashObject.as_setMemberVehicle(slotIdx, slotCost, veh) if self._isDAAPIInited() else None

    def as_setTotalLabelS(self, hasTotalLevelError, totalLevelLabel):
        return self.flashObject.as_setTotalLabel(hasTotalLevelError, totalLevelLabel) if self._isDAAPIInited() else None

    def as_getCandidatesDPS(self):
        return self.flashObject.as_getCandidatesDP() if self._isDAAPIInited() else None