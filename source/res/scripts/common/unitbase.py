# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/UnitBase.py
# Compiled at: 2013-12-30 03:37:52
import os
import sys
import time
import struct
import nations
import constants
from constants import VEHICLE_CLASSES, VEHICLE_CLASS_INDICES, IS_DEVELOPMENT
from items import vehicles
import UnitRoster
from UnitRoster import UnitRoster, UnitRosterSlot, _getVehClassTag, _BAD_CLASS_INDEX, _DEFAULT_ROSTER_SLOT_PACK, buildNamesDict, _reprBitMaskFromDict
from debug_utils import *

class UNIT_STATE():
    LOCKED = 1
    INVITE_ONLY = 2
    PRE_QUEUE = 4
    IN_QUEUE = 8
    PRE_SEARCH = 16
    IN_SEARCH = 32
    DEV_MODE = 64
    IN_ARENA = 128
    DEFAULT = 0
    MODAL_STATES = PRE_QUEUE | IN_QUEUE | PRE_SEARCH | IN_SEARCH
    CHANGING_TO_ARENA = IN_QUEUE | IN_ARENA


UNIT_STATE_NAMES = buildNamesDict(UNIT_STATE)

class UNIT_ERROR():
    OK = 0
    ALREADY_JOINED_UNIT = 1
    UNIT_MGR_ENTITY_CREATION_FAIL = 2
    UNIT_ADD_FAIL = 3
    CANT_FIND_UNIT_MGR = 4
    ADD_PLAYER_FAIL = 5
    NO_UNIT_MGR = 6
    WRONG_UNIT_REQUISITES = 7
    REMOVE_PLAYER_FAIL = 8
    GET_VEHICLE_FAIL = 9
    ADD_MEMBER_FAIL = 10
    SET_MEMBER_READY_FAIL = 11
    ASSIGN_MEMBER_FAIL = 12
    FAIL_UNIT_METHOD = 13
    BAD_SLOT_IDX = 14
    INSUFFICIENT_ROLE = 15
    NO_UNIT = 16
    BAD_ROSTER_PACK = 17
    TOO_MANY_ROSTERS = 18
    JOIN_CTX_LOCK = 19
    CANT_INVITE = 20
    TIMEOUT = 21
    NOT_READY = 22
    NOT_IN_QUEUE = 23
    NOT_IDLE = 24
    NOT_IN_SEARCH = 25
    BAD_JOINING_ACC = 26
    PLAYER_IGNORED = 27
    NOT_INVITED = 28
    REMOVED_PLAYER = 29
    OFFLINE_PLAYER = 30
    KICKED_PLAYER = 31
    UNIT_RESTORED = 32
    ACCOUNT_RESTORED = 33
    GET_READY_VEHICLE_FAIL = 34
    COOLDOWN = 35
    UNIT_ASSEMBLER_TIMEOUT = 36
    ALREADY_INVITED = 37
    HAS_IN_ARENA_MEMBERS = 38
    KICKED_CANDIDATE = 39
    INVITE_REMOVED = 40
    BAD_ACCOUNT_TYPE = 41
    BAD_POINTS_SUM = 42
    WAITING_FOR_JOIN = 43
    BAD_VEHICLE_LEVEL = 44


class UNIT_SLOT():
    ANY = -1
    REMOVE = -2


INV_ID_CLEAR_VEHICLE = 0

class UNIT_OP():
    SET_VEHICLE = 1
    SET_MEMBER = 2
    DEL_MEMBER = 3
    ADD_PLAYER = 4
    REMOVE_PLAYER = 5
    READY_MASK = 6
    SET_SLOT = 7
    CLEAR_VEHICLE = 8
    VEHICLE_DICT = 9
    UNIT_STATE = 10
    CLOSE_SLOT = 11
    OPEN_SLOT = 12
    SET_COMMENT = 13
    CHANGE_ROLE = 14
    MODAL_TIMESTAMP = 15


class UNIT_ROLE():
    DEFAULT = 0
    INVITED = 1
    COMMANDER_UPDATES = 2
    ADD_REMOVE_MEMBERS = 4
    INVITE_KICK_PLAYERS = 8
    CHANGE_ROSTER = 16
    START_STOP_BATTLE = 32
    IN_ARENA = 64
    OFFLINE = 128
    CREATOR = COMMANDER_UPDATES | ADD_REMOVE_MEMBERS | INVITE_KICK_PLAYERS | CHANGE_ROSTER | START_STOP_BATTLE
    SELF_ONLY = 65536
    SELF_UNLOCKED = 131072
    NON_IDLE = 262144


UNIT_ROLE_NAMES = buildNamesDict(UNIT_ROLE)
VEHICLE_CLASS_SPG = VEHICLE_CLASS_INDICES.get('SPG', _BAD_CLASS_INDEX)

class UNIT_BROWSER_CMD():
    REFRESH = 0
    LEFT = 1
    RIGHT = 2


class UNIT_BROWSER_ERROR():
    OK = 0
    UNSUBSCRIBED = 1
    PAGING_ERROR = 2
    ACCEPT_TIMEOUT = 3
    BAD_ACCEPT_CONTEXT = 4
    SEARCH_CANCELED = 5
    ACCEPT_CANCELED = 6
    ALREADY_SUBSCRIBED = 7
    NOT_SUBSCRIBED = 8
    SERVICE_UNAVAILABLE = 9


class UNIT_PUBLISHER_ERROR():
    OK = 0
    ALREADY_PUBLISHED = 1
    NOT_PUBLISHED = 2


class UNIT_NOTIFY_CMD():
    SET_VEHICLE = 1
    PLAYER_ONLINE = 2
    TRANSFER_LEADERSHIP = 3
    PUBLISH_STATE_CHANGE = 4
    SET_MEMBER_READY = 5


class CLIENT_UNIT_CMD():
    NONE = 0
    LEAVE_UNIT = 1
    START_UNIT_BATTLE = 2
    STOP_UNIT_BATTLE = 3
    START_AUTO_SEARCH = 4
    STOP_AUTO_SEARCH = 5
    SET_UNIT_MEMBER = 6
    SET_UNIT_VEHICLE = 7
    FIT_UNIT_MEMBER = 8
    ASSIGN_UNIT_MEMBER = 9
    REASSIGN_UNIT_MEMBER = 10
    SET_UNIT_MEMBER_READY = 11
    KICK_UNIT_PLAYER = 12
    LOCK_UNIT = 13
    OPEN_UNIT = 14
    CLOSE_UNIT_SLOT = 15
    SET_ROSTER_SLOT = 16
    SET_UNIT_COMMENT = 17
    SET_UNIT_DEV_MODE = 18


class UNIT_NOTIFY_ID():
    PARENT_UNIT_MGR = -1


def packPascalString(s):
    if isinstance(s, unicode):
        s = s.encode('utf8')
    length = len(s)
    if length > 255:
        length = 255
        s = s[:255]
        try:
            u = unicode(s, 'utf8')
        except UnicodeDecodeError:
            s = s[:-1]
            length -= 1

    buffer = struct.pack('<B', length)
    buffer += s
    return buffer


def unpackPascalString(bufferString, offset=0):
    lenString = struct.unpack_from('<B', bufferString, offset)[0]
    start = offset + 1
    fin = start + lenString
    retString = bufferString[start:fin]
    return (retString, lenString + 1)


class UnitBase():
    MAX_CLOSED_SLOTS = 2
    MAX_UNIT_POINTS_SUM = 42
    MAX_UNIT_ASSEMBLER_ARTY = 2

    def __init__(self, slotDefs={}, slotCount=0, packedRoster='', packedUnit=''):
        if packedUnit:
            self._roster = UnitRoster()
            self.unpack(packedUnit)
        else:
            if slotDefs and not slotCount:
                slotCount = len(slotDefs)
            self._roster = UnitRoster(slotDefs, slotCount, packedRoster)
            self._freeSlots = set(xrange(0, slotCount))
            self._dirty = 1
            self._state = UNIT_STATE.DEFAULT
            self._initClean()

    def _initClean(self):
        self._members = {}
        self._vehicles = {}
        self._players = {}
        self._playerSlots = {}
        self._readyMask = 0
        self._fullReadyMask = 0
        self._strComment = ''
        self._packedOps = ''
        self._packedCmdrOps = ''
        self._closedSlotMask = 0
        self._notifications = []
        self._reservedSlots = set()
        self._modalTimestamp = 0

    def _setVehicle(self, playerID, vehTypeCompDescr, vehInvID):
        veh = self._vehicles.get(playerID)
        if not veh or veh['vehTypeCompDescr'] != vehTypeCompDescr:
            itemTypeIdx, nationIdx, inNationIdx = vehicles.parseIntCompactDescr(vehTypeCompDescr)
            vehType = vehicles.g_cache.vehicle(nationIdx, inNationIdx)
            classTag = _getVehClassTag(vehType)
            vehClassIdx = VEHICLE_CLASS_INDICES.get(classTag, _BAD_CLASS_INDEX)
            self._vehicles[playerID] = dict(vehTypeCompDescr=vehTypeCompDescr, vehInvID=vehInvID, nationIdx=nationIdx, inNationIdx=inNationIdx, vehLevel=vehType.level, vehClassIdx=vehClassIdx)
            self._storeOp('<BqHi', UNIT_OP.SET_VEHICLE, playerID, vehTypeCompDescr, vehInvID)
            self._storeNotification(playerID, UNIT_NOTIFY_CMD.SET_VEHICLE, [vehInvID])
            self._dirty = 1
            return True

    def _clearVehicle(self, playerID):
        self._vehicles.pop(playerID, None)
        slotIdx = self._playerSlots.get(playerID)
        if slotIdx is not None:
            self.setMemberReady(playerID, False)
        self._dirty = 1
        self._storeOp('<Bq', UNIT_OP.CLEAR_VEHICLE, playerID)
        self._storeNotification(playerID, UNIT_NOTIFY_CMD.SET_VEHICLE, [0])
        return

    def _setMember(self, playerID, slotChosenIdx):
        member = dict(playerID=playerID, slotIdx=slotChosenIdx)
        self._members[slotChosenIdx] = member
        self._freeSlots.discard(slotChosenIdx)
        self._playerSlots[playerID] = slotChosenIdx
        self._fullReadyMask |= 1 << slotChosenIdx
        self._storeOp('<BqB', UNIT_OP.SET_MEMBER, playerID, slotChosenIdx)
        self._dirty = 1

    def _delMemberBySlot(self, slotIdx):
        member = self._members.get(slotIdx, None)
        if not member:
            return False
        else:
            playerID = member['playerID']
            self.setMemberReady(playerID, False)
            self._members.pop(slotIdx)
            self._freeSlots.add(slotIdx)
            self._playerSlots.pop(playerID, None)
            clearMask = ~(1 << slotIdx)
            self._fullReadyMask &= clearMask
            self._dirty = 1
            self._storeOp('<BB', UNIT_OP.DEL_MEMBER, slotIdx)
            return True

    def _addPlayer(self, playerID, **kwargs):
        self._players[playerID] = kwargs
        self._dirty = 1
        packed = struct.pack('<qiiBBHH', playerID, kwargs.get('accountID', 0), kwargs.get('timeJoin', 0), kwargs.get('role', 0), kwargs.get('igrType', 0), kwargs.get('rating', 0), kwargs.get('peripheryID', 0))
        packed += packPascalString(kwargs.get('nickName', ''))
        packed += packPascalString(kwargs.get('clanAbbrev', ''))
        self._appendOp(UNIT_OP.ADD_PLAYER, packed)

    def _removePlayer(self, playerID):
        self._players.pop(playerID, None)
        self._vehicles.pop(playerID, None)
        self._dirty = 1
        self._storeOp('<Bq', UNIT_OP.REMOVE_PLAYER, playerID)
        return

    def _changePlayerRole(self, playerID, roleFlags):
        playerData = self._players.get(playerID)
        if playerData:
            playerData['role'] = roleFlags
            self._dirty = 1
            self._storeOp('<BqB', UNIT_OP.CHANGE_ROLE, playerID, roleFlags)

    def _setRosterSlot(self, rosterSlotIdx, packedSlot):
        packedArgs = struct.pack('<B', rosterSlotIdx)
        packedArgs += packedSlot
        slot = UnitRosterSlot(packed=packedSlot)
        if slot.vehTypeCompDescr is None and slot.nationMask == 0 and slot.vehClassMask == 0:
            self._roster.slots.pop(rosterSlotIdx, None)
        else:
            neighbourSlotIdx = rosterSlotIdx ^ 1
            neighbourSlot = self._roster.slots.get(neighbourSlotIdx)
            if neighbourSlot and packedSlot == _DEFAULT_ROSTER_SLOT_PACK:
                LOG_DAN('_setRosterSlot: removing default slotIdx=%s' % rosterSlotIdx)
                self._roster.slots.pop(rosterSlotIdx, None)
            else:
                self._roster.slots[rosterSlotIdx] = slot
                if neighbourSlot and neighbourSlot.pack() == _DEFAULT_ROSTER_SLOT_PACK:
                    LOG_DAN('_setRosterSlot: removing default neighbour slotIdx=%s' % rosterSlotIdx)
                    self._roster.slots.pop(neighbourSlotIdx, None)
        self._roster.pack()
        self._dirty = 1
        self._appendOp(UNIT_OP.SET_SLOT, packedArgs)
        return

    def isEmpty(self):
        for playerID, playerInfo in self._players.iteritems():
            role = playerInfo.get('role', 0)
            if role & UNIT_ROLE.INVITED == 0:
                return False

        return True

    def pack(self):
        packed = self._roster.getPacked()
        members = self._members
        players = self._players
        vehs = self._vehicles
        packed += struct.pack('<BBBBBBi', len(members), len(vehs), len(players), self._readyMask, self._state, self._closedSlotMask, self._modalTimestamp)
        for playerID, veh in vehs.iteritems():
            packed += struct.pack('<qiH', playerID, veh['vehInvID'], veh['vehTypeCompDescr'])

        for slotIdx, member in members.iteritems():
            packed += struct.pack('<Bq', slotIdx, member['playerID'])

        for playerID, playerData in players.iteritems():
            packed += struct.pack('<qiiBBHH', playerID, playerData.get('accountID', 0), playerData.get('timeJoin', 0), playerData.get('role', 0), playerData.get('igrType', 0), playerData.get('rating', 0), playerData.get('peripheryID', 0))
            packed += packPascalString(playerData.get('nickName', ''))
            packed += packPascalString(playerData.get('clanAbbrev', ''))

        packed += packPascalString(self._strComment)
        self._packed = packed
        self._dirty = 0
        return packed

    _BHB_SIZE = struct.calcsize('<BHB')
    _BBBBBBi_SIZE = struct.calcsize('<BBBBBBi')
    _Bq_SIZE = struct.calcsize('<Bq')
    _qiiBBHH_SIZE = struct.calcsize('<qiiBBHH')
    _qiH_SIZE = struct.calcsize('<qiH')
    _Hi_SIZE = struct.calcsize('<Hi')
    _Hq_SIZE = struct.calcsize('<Hq')

    def unpack(self, packed):
        self._initClean()
        unpacking = self._roster.unpack(packed)
        slotCount = max(self._roster.slots.iterkeys()) / 2 + 1
        self._freeSlots = set(xrange(0, slotCount))
        memberCount, vehCount, playerCount, self._readyMask, self._state, self._closedSlotMask, self._modalTimestamp = struct.unpack_from('<BBBBBBi', unpacking)
        unpacking = unpacking[self._BBBBBBi_SIZE:]
        for i in xrange(0, vehCount):
            playerID, vehInvID, vehTypeCompDescr = struct.unpack_from('<qiH', unpacking)
            self._setVehicle(playerID, vehTypeCompDescr, vehInvID)
            unpacking = unpacking[self._qiH_SIZE:]

        for i in xrange(0, memberCount):
            slotIdx, playerID = struct.unpack_from('<Bq', unpacking)
            self._setMember(playerID, slotIdx)
            unpacking = unpacking[self._Bq_SIZE:]

        sz = self._qiiBBHH_SIZE
        for i in xrange(0, playerCount):
            playerID, accountID, timeJoin, role, igrType, rating, peripheryID = struct.unpack_from('<qiiBBHH', unpacking)
            nickName, lenNickBytes = unpackPascalString(unpacking, sz)
            clanAbbrev, lenClanBytes = unpackPascalString(unpacking, sz + lenNickBytes)
            unpacking = unpacking[sz + lenNickBytes + lenClanBytes:]
            self._addPlayer(playerID, accountID=accountID, timeJoin=timeJoin, role=role, rating=rating, nickName=nickName, clanAbbrev=clanAbbrev, peripheryID=peripheryID, igrType=igrType)

        for slotIdx in range(0, 7):
            slotMask = 1 << slotIdx
            if self._closedSlotMask & slotMask:
                self._closeSlot(slotIdx)

        self._strComment, lenCommentBytes = unpackPascalString(unpacking, 0)
        unpacking = unpacking[lenCommentBytes:]
        lengthDiff = len(packed) - len(unpacking)
        self._packed = packed[:lengthDiff]
        self._packedOps = ''
        self._dirty = 0
        return unpacking

    def isDirty(self):
        return self._dirty

    def getPacked(self):
        if self._dirty:
            return self.pack()
        else:
            return self._packed

    def isReady(self):
        readyMask = self._readyMask
        return readyMask == self._fullReadyMask and readyMask

    def isLocked(self):
        return self._state & UNIT_STATE.LOCKED

    def isInviteOnly(self):
        return self._state & UNIT_STATE.INVITE_ONLY

    def isIdle(self):
        return self._state & UNIT_STATE.MODAL_STATES == 0

    def isDevMode(self):
        return self._state & UNIT_STATE.DEV_MODE

    def isInArena(self):
        return self._state & UNIT_STATE.IN_ARENA

    def __repr__(self):
        repr = 'Unit(\n  _members len=%s {' % len(self._members)
        for slotIdx, member in self._members.iteritems():
            repr += '\n    [%d] %s' % (slotIdx, member)

        repr += '\n  },'
        repr += '\n  state=0x%02X, readyMask=0x%02X, fullReadyMask=0x%02X, closedSlotMask=0x%02X' % (self._state,
         self._readyMask,
         self._fullReadyMask,
         self._closedSlotMask)
        repr += '\n  state(names):%s' % _reprBitMaskFromDict(self._state, UNIT_STATE_NAMES)
        repr += '\n  modalTimestamp:%s' % self._modalTimestamp
        repr += '\n  _vehicles len=%s {' % len(self._vehicles)
        for playerID, veh in self._vehicles.iteritems():
            repr += '\n    [%d] %s' % (playerID, veh)

        repr += '\n  },'
        repr += '\n  _players len=%s {' % len(self._players)
        for playerID, playerData in self._players.iteritems():
            repr += '\n    [%d] %s role=%s' % (playerID, playerData, _reprBitMaskFromDict(playerData.get('role', 0), UNIT_ROLE_NAMES))

        repr += '\n  },'
        repr += '\n  _freeSlots=%r,' % self._freeSlots
        repr += '\n  _roster=%r' % self._roster
        repr += '\n  _strComment=%r' % self._strComment
        repr += '\n)'
        return repr

    def dump(self):
        repr = 'Unit(\n membs(%s)={' % len(self._members)
        for slotIdx, member in self._members.iteritems():
            repr += '%d:%s, ' % (slotIdx, member.get('playerID', 0))

        repr += '},'
        repr += '\n state=%02X, rdy=%02X, fullRdy=%02X, closed=%02X' % (self._state,
         self._readyMask,
         self._fullReadyMask,
         self._closedSlotMask)
        repr += ', stamp:%s, free=%r' % (self._modalTimestamp, list(self._freeSlots))
        repr += '\n vehs(%s)={' % len(self._vehicles)
        for playerID, veh in self._vehicles.iteritems():
            repr += '%d:%s, ' % (playerID, veh.get('vehTypeCompDescr', 0))

        repr += '},'
        repr += '\n plrs(%s)={' % len(self._players)
        for playerID, playerData in self._players.iteritems():
            repr += '%d:%r:%02X, ' % (playerID, playerData.get('nickName', ''), playerData.get('role', 0))

        repr += '},'
        repr += '\n roster=%r' % self._roster.getPacked()
        repr += '\n)'
        return repr

    def setMemberReady(self, playerID, isReady=True):
        slotIdx = self._playerSlots.get(playerID)
        if slotIdx is None:
            return False
        else:
            prevReadyMask = self._readyMask
            if isReady:
                veh = self._vehicles.get(playerID)
                if veh is None:
                    return False
                newReadyMask = prevReadyMask | 1 << slotIdx
            else:
                newReadyMask = prevReadyMask & ~(1 << slotIdx)
            if newReadyMask != prevReadyMask:
                self._readyMask = newReadyMask
                self._storeOp('<BB', UNIT_OP.READY_MASK, newReadyMask)
                self._dirty = 1
                self._storeNotification(playerID, UNIT_NOTIFY_CMD.SET_MEMBER_READY, [isReady])
            else:
                return True

    def _setModalTimestamp(self, timestamp):
        self._modalTimestamp = timestamp
        self._storeOp('<Bi', UNIT_OP.MODAL_TIMESTAMP, timestamp)
        self._dirty = 1

    def _setReadyMask(self, mask):
        self._readyMask = mask

    def _setUnitState(self, state):
        self._state = state

    def _closeSlot(self, slotIdx):
        self._closedSlotMask |= 1 << slotIdx
        self._freeSlots.discard(slotIdx)
        self._dirty = 1
        self._storeOp('<BB', UNIT_OP.CLOSE_SLOT, slotIdx)

    def getClosedSlotsCount(self):
        count = 0
        for i in xrange(UnitRoster._MAX_SLOTS):
            if self._closedSlotMask & 1 << i:
                count += 1

        return count

    def getPointsSum(self):
        sum = 0
        for slotIdx, member in self._members.iteritems():
            playerID = member.get('playerID', 0)
            veh = self._vehicles.get(playerID)
            if veh:
                sum += veh.get('vehLevel', 0)

        return sum

    def checkVehicleLevelsRange(self, minLvl, maxLvl):
        for slotIdx, member in self._members.iteritems():
            playerID = member.get('playerID', 0)
            veh = self._vehicles.get(playerID)
            if veh:
                lvl = veh.get('vehLevel', 0)
                if lvl < minLvl or maxLvl < lvl:
                    return False

        return True

    def getArtyCount(self):
        count = 0
        for slotIdx, member in self._members.iteritems():
            playerID = member.get('playerID', 0)
            veh = self._vehicles.get(playerID)
            if veh and veh['vehClassIdx'] == VEHICLE_CLASS_SPG:
                count += 1

        return count

    def hasInArenaMembers(self):
        for slotIdx, member in self._members.iteritems():
            playerID = member.get('playerID', 0)
            role = self.getAccountRole(playerID)
            if role & UNIT_ROLE.IN_ARENA:
                return True

        return False

    def _openSlot(self, slotIdx):
        self._closedSlotMask &= ~(1 << slotIdx)
        self._freeSlots.add(slotIdx)
        self._dirty = 1
        self._storeOp('<BB', UNIT_OP.OPEN_SLOT, slotIdx)

    def _reserveUnitSlot(self, unitSlotIdx):
        self._reservedSlots.add(unitSlotIdx)
        reservedRosterSlot = UnitRosterSlot()
        reservedRosterSlot.vehTypeCompDescr = 0
        for slotIdx in (unitSlotIdx * 2, unitSlotIdx * 2 + 1):
            self._roster.slots[slotIdx] = reservedRosterSlot

    def setComment(self, strComment):
        self._strComment = strComment
        packed = packPascalString(strComment)
        self._appendOp(UNIT_OP.SET_COMMENT, packed)
        self._dirty = 1
        return True

    def _storeOp(self, format, op, *args):
        pass

    def _appendOp(self, op, packedArgs):
        pass

    def _appendCmdrOp(self, op, packedArgs):
        pass

    def _storeNotification(self, playerID, notifyCmd, argList=[]):
        pass

    def _unpackRosterSlot(self, packedOps):
        rosterSlotIdx = struct.unpack_from('<B', packedOps)[0]
        opLen = UnitRosterSlot.getPackSize(packedOps[1]) + 1
        packedSlot = packedOps[1:opLen]
        self._setRosterSlot(rosterSlotIdx, packedSlot)
        return packedOps[opLen:]

    def _packVehicleDict(self, playerID, vehDict={}):
        packedArgs = struct.pack('<Hq', len(vehDict), playerID)
        for vehTypeCompDescr, vehInvID in vehDict.iteritems():
            packedArgs += struct.pack('<Hi', vehTypeCompDescr, vehInvID)

        self._appendCmdrOp(UNIT_OP.VEHICLE_DICT, packedArgs)

    def _packFullVehDictUpdates(self):
        for playerID, playerData in self._players.iteritems():
            if playerData and playerData.get('role', 0) & UNIT_ROLE.INVITED == 0:
                vehDict = playerData.get('vehDict')
                if vehDict:
                    self._packVehicleDict(playerID, vehDict)

    def _unpackVehicleDict(self, packedOps):
        vehCount, playerID = struct.unpack_from('<Hq', packedOps)
        vehDict = {}
        opLen = self._Hq_SIZE
        _Hi_SIZE = self._Hi_SIZE
        for i in xrange(vehCount):
            vehTypeCompDescr, vehInvID = struct.unpack_from('<Hi', packedOps, opLen)
            vehDict[vehTypeCompDescr] = vehInvID
            opLen += _Hi_SIZE

        playerData = self._players.get(playerID)
        if playerData:
            playerData['vehDict'] = vehDict
        return packedOps[opLen:]

    def _unpackPlayer(self, packedOps):
        sz = self._qiiBBHH_SIZE
        playerID, accountID, timeJoin, role, igrType, rating, peripheryID = struct.unpack_from('<qiiBBHH', packedOps)
        nickName, lenNickBytes = unpackPascalString(packedOps, sz)
        clanAbbrev, lenClanBytes = unpackPascalString(packedOps, sz + lenNickBytes)
        playerInfo = dict(accountID=accountID, role=role, timeJoin=timeJoin, rating=rating, nickName=nickName, clanAbbrev=clanAbbrev, peripheryID=peripheryID, igrType=igrType)
        self._addPlayer(playerID, **playerInfo)
        return packedOps[sz + lenNickBytes + lenClanBytes:]

    def _unpackComment(self, packedOps):
        strComment, lenBytes = unpackPascalString(packedOps, 0)
        self.setComment(strComment)
        return packedOps[lenBytes:]

    def unpackOps(self, packedOps=''):
        invokedOps = set()
        while len(packedOps):
            opCode = struct.unpack_from('<B', packedOps)[0]
            format, methodName = _unitOpUnpackDefs.get(opCode, (None, None))
            if methodName:
                method = getattr(self, methodName)
                if format:
                    args = struct.unpack_from(format, packedOps, 1)
                    opLen = struct.calcsize(format) + 1
                    method(*args)
                    packedOps = packedOps[opLen:]
                else:
                    packedOps = method(packedOps[1:])
                invokedOps.add(opCode)

        return invokedOps


_unitOpUnpackDefs = {UNIT_OP.SET_VEHICLE: ('<qHi', '_setVehicle'),
 UNIT_OP.SET_MEMBER: ('<qB', '_setMember'),
 UNIT_OP.DEL_MEMBER: ('<B', '_delMemberBySlot'),
 UNIT_OP.ADD_PLAYER: ('', '_unpackPlayer'),
 UNIT_OP.REMOVE_PLAYER: ('<q', '_removePlayer'),
 UNIT_OP.READY_MASK: ('<B', '_setReadyMask'),
 UNIT_OP.SET_SLOT: ('', '_unpackRosterSlot'),
 UNIT_OP.CLEAR_VEHICLE: ('<q', '_clearVehicle'),
 UNIT_OP.VEHICLE_DICT: ('', '_unpackVehicleDict'),
 UNIT_OP.UNIT_STATE: ('<B', '_setUnitState'),
 UNIT_OP.CLOSE_SLOT: ('<B', '_closeSlot'),
 UNIT_OP.OPEN_SLOT: ('<B', '_openSlot'),
 UNIT_OP.SET_COMMENT: ('', '_unpackComment'),
 UNIT_OP.CHANGE_ROLE: ('<qB', '_changePlayerRole'),
 UNIT_OP.MODAL_TIMESTAMP: ('<i', '_setModalTimestamp')}