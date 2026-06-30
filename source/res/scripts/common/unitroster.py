# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/UnitRoster.py
# Compiled at: 2013-10-30 14:12:29
import os
import sys
import time
import struct
import nations
import constants
from items import vehicles
from constants import VEHICLE_CLASSES, VEHICLE_CLASS_INDICES
_BAD_CLASS_INDEX = 16

class UnitRoster:
    _MAX_SLOTS = 7

    def __init__(self, slotDefs={}, slotCount=_MAX_SLOTS, packedRoster=''):
        if packedRoster:
            self.unpack(packedRoster)
            return
        else:
            if slotDefs and isinstance(slotDefs, dict) and len(slotDefs) <= slotCount * 2 and min(slotDefs.iterkeys()) >= 0 and max(slotDefs.iterkeys()) < slotCount * 2:
                self.slots = dict(((i, UnitRosterSlot(**slotDef)) for i, slotDef in slotDefs.iteritems()))
                self.pack()
            else:
                if slotCount:
                    self.slots = dict(((i * 2, UnitRosterSlot()) for i in xrange(0, slotCount)))
                else:
                    self.slots = {}
                self._packed = None
            return

    def __repr__(self):
        repr = 'UnitRoster( slots len=%s' % len(self.slots)
        for n, slot in self.slots.iteritems():
            repr += '\n    [%d] %s' % (n, slot)

        repr += '\n)'
        return repr

    def pack(self):
        slots = self.slots
        packed = struct.pack('<B', len(slots))
        for idx, slot in slots.iteritems():
            packed += struct.pack('<B', idx)
            packed += slot.pack()

        self._packed = packed
        return packed

    def unpack(self, packed):
        self.slots = {}
        slotsLen = struct.unpack_from('<B', packed)[0]
        unpacking = packed[1:]
        for i in range(0, slotsLen):
            slot = UnitRosterSlot()
            idx = struct.unpack_from('<B', unpacking)[0]
            unpacking = slot.unpack(unpacking[1:])
            self.slots[idx] = slot

        lengthDiff = len(packed) - len(unpacking)
        self._packed = packed[:lengthDiff]
        return unpacking

    def getPacked(self):
        return self._packed or self.pack()

    def checkVehicleList(self, vehTypeCompDescrList, unitSlotIdx=None):
        for vehTypeCompDescr in vehTypeCompDescrList:
            res, chosenSlotIdx = self.checkVehicle(vehTypeCompDescr, unitSlotIdx)
            if res:
                return True

        return False

    def matchVehicleList(self, vehTypeCompDescrList, unitSlotIdx=None):
        matchList = []
        for vehTypeCompDescr in vehTypeCompDescrList:
            res, chosenSlotIdx = self.checkVehicle(vehTypeCompDescr, unitSlotIdx)
            if res:
                matchList.append(vehTypeCompDescr)

        return matchList

    def matchVehicleListToSlotList(self, vehTypeCompDescrList, unitSlotIdxList=[]):
        matchDict = {}
        for vehTypeCompDescr in vehTypeCompDescrList:
            itemTypeIdx, nationIdx, inNationIdx = vehicles.parseIntCompactDescr(vehTypeCompDescr)
            slotList = []
            for idx in unitSlotIdxList:
                res, chosenSlotIdx = self.__checkVehicleForUnitSlot(nationIdx, inNationIdx, vehTypeCompDescr, idx)
                if res:
                    slotList.append(chosenSlotIdx)

            if slotList:
                matchDict[vehTypeCompDescr] = slotList

        return matchDict

    def checkVehicle(self, vehTypeCompDescr, unitSlotIdx=None):
        itemTypeIdx, nationIdx, inNationIdx = vehicles.parseIntCompactDescr(vehTypeCompDescr)
        if unitSlotIdx is None:
            for i, slot in self.slots.iteritems():
                if slot.checkVehicle(nationIdx, inNationIdx, vehTypeCompDescr):
                    return (True, i / 2)

        else:
            if isinstance(unitSlotIdx, int):
                return self.__checkVehicleForUnitSlot(nationIdx, inNationIdx, vehTypeCompDescr, unitSlotIdx)
            for idx in unitSlotIdx:
                res, chosenSlotIdx = self.__checkVehicleForUnitSlot(nationIdx, inNationIdx, vehTypeCompDescr, idx)
                if res:
                    return (res, chosenSlotIdx)

        return (False, None)

    def __checkVehicleForUnitSlot(self, nationIdx, inNationIdx, vehTypeCompDescr, unitSlotIdx):
        for i in (0, 1):
            rosterSlotIdx = unitSlotIdx * 2 + i
            slot = self.slots.get(rosterSlotIdx)
            if slot and slot.checkVehicle(nationIdx, inNationIdx, vehTypeCompDescr):
                return (True, unitSlotIdx)

        return (False, unitSlotIdx)


_DFLT_MASK = 255

def _makeBitMask(nameList, nameIndex):
    mask = 0
    if nameList:
        for name in nameList:
            index = nameIndex.get(name, -1)
            if index >= 0:
                mask |= 1 << index

    return mask or _DFLT_MASK


def _reprBitMask(bitMask, nameList):
    repr = ''
    if bitMask:
        for i, n in enumerate(nameList):
            if 1 << i & bitMask:
                repr += n + ','

    return repr


def _reprBitMaskFromDict(bitMask, nameDict):
    repr = ''
    if bitMask:
        for nameMask, name in nameDict.iteritems():
            if nameMask & bitMask == nameMask and nameMask:
                repr += name + ','

    else:
        return nameDict.get(0, '')
    return repr


def buildNamesDict(constDefClass):
    ret = {}
    for k, v in constDefClass.__dict__.iteritems():
        if k[0] != '_':
            ret[v] = k

    return ret


def _getVehClassTag(vehType):
    for classTag in vehicles.VEHICLE_CLASS_TAGS.intersection(vehType.tags):
        return classTag


def _vehType__repr__(self):
    return 'VehicleType( name=%r, id=%s, tags=%s, level=%s, description=%r )' % (self.name,
     str(self.id),
     str(self.tags),
     self.level,
     getattr(self, 'description', ''))


class UnitRosterSlot:
    __EXACT_TYPE_PREFIX = '\x00'
    __DEFAULT_LEVELS = (1, 8)
    __DEFAULT_LEVELS_RANGE = xrange(__DEFAULT_LEVELS[0], __DEFAULT_LEVELS[1] + 1)

    def __init__(self, vehTypeCompDescr=None, nationNames=[], levels=(1, 8), vehClassNames=[], packed=''):
        if packed:
            self.unpack(packed)
            return
        else:
            self.vehTypeCompDescr = vehTypeCompDescr
            if vehTypeCompDescr is not None:
                return
            self.nationMask = _makeBitMask(nationNames, nations.INDICES)
            self.vehClassMask = _makeBitMask(vehClassNames, constants.VEHICLE_CLASS_INDICES)
            if isinstance(levels, int) and levels in UnitRosterSlot.__DEFAULT_LEVELS_RANGE:
                self.levels = (levels, levels)
            elif isinstance(levels, tuple) and len(levels) == 2 and levels[0] in UnitRosterSlot.__DEFAULT_LEVELS_RANGE and levels[1] in UnitRosterSlot.__DEFAULT_LEVELS_RANGE:
                self.levels = levels
            else:
                self.levels = UnitRosterSlot.__DEFAULT_LEVELS
            return

    def __repr__(self):
        if self.vehTypeCompDescr is None:
            strNations = _reprBitMask(self.nationMask, nations.NAMES)
            strVehicles = _reprBitMask(self.vehClassMask, constants.VEHICLE_CLASSES)
            return 'UnitRosterSlot( levels=%s, nationMask=0x%02X, vehClassMask=0x%02X, nations=[%s], classes=[%s] )' % (self.levels,
             self.nationMask,
             self.vehClassMask,
             strNations,
             strVehicles)
        else:
            return 'UnitRosterSlot( vehTypeCompDescr=%s ) -- packed:%r' % (self.vehTypeCompDescr, self.pack())
            return

    def pack(self):
        if self.vehTypeCompDescr is None:
            level0, level1 = self.levels
            levelMask = level0 - 1 & 15 | (level1 - 1 & 15) << 4
            return struct.pack('<BHB', self.vehClassMask, self.nationMask, levelMask)
        else:
            return UnitRosterSlot.__EXACT_TYPE_PREFIX + struct.pack('<H', self.vehTypeCompDescr)
            return

    __BHB_SIZE = struct.calcsize('<BHB')
    __BH_SIZE = struct.calcsize('<BH')

    def unpack(self, packed):
        if packed[0] != UnitRosterSlot.__EXACT_TYPE_PREFIX:
            self.vehTypeCompDescr = None
            self.vehClassMask, self.nationMask, levelMask = struct.unpack_from('<BHB', packed)
            level0 = (levelMask & 15) + 1
            level1 = (levelMask >> 4 & 15) + 1
            self.levels = (level0, level1)
            return packed[self.__BHB_SIZE:]
        else:
            self.__dict__.clear()
            self.vehTypeCompDescr = struct.unpack_from('<H', packed, 1)[0]
            return packed[self.__BH_SIZE:]
            return

    @staticmethod
    def getPackSize(firstByte):
        if firstByte != UnitRosterSlot.__EXACT_TYPE_PREFIX:
            return UnitRosterSlot.__BHB_SIZE
        else:
            return UnitRosterSlot.__BH_SIZE

    def isDefault(self):
        return self.pack() == _DEFAULT_ROSTER_SLOT_PACK

    def checkVehicle(self, nationIdx, inNationIdx, vehTypeCompDescr):
        if self.vehTypeCompDescr is not None:
            return self.vehTypeCompDescr == vehTypeCompDescr
        elif not self.nationMask & 1 << nationIdx:
            return False
        else:
            vehType = vehicles.g_cache.vehicle(nationIdx, inNationIdx)
            level = vehType.level
            if not (self.levels[0] <= level and level <= self.levels[1]):
                return False
            classTag = _getVehClassTag(vehType)
            classIndex = VEHICLE_CLASS_INDICES.get(classTag, _BAD_CLASS_INDEX)
            return False if not self.vehClassMask & 1 << classIndex else True


_DEFAULT_ROSTER_SLOT_PACK = UnitRosterSlot().pack()