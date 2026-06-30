# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/account_shared.py
# Compiled at: 2013-10-30 10:08:43
import time
import collections
from items import vehicles
from constants import IGR_TYPE

class AmmoIterator(object):

    def __init__(self, ammo):
        self.__ammo = ammo
        self.__idx = 0

    def __iter__(self):
        return self

    def next(self):
        if self.__idx >= len(self.__ammo):
            raise StopIteration
        idx = self.__idx
        self.__idx += 2
        return (abs(self.__ammo[idx]), self.__ammo[idx + 1])


class LayoutIterator(object):

    def __init__(self, layout):
        self.__layout = layout
        self.__idx = 0

    def __iter__(self):
        return self

    def next(self):
        if self.__idx >= len(self.__layout):
            raise StopIteration
        idx = self.__idx
        self.__idx += 2
        compDescr = self.__layout[idx]
        return (abs(compDescr), self.__layout[idx + 1], compDescr < 0)


def getAmmoDiff(ammo1, ammo2):
    diff = collections.defaultdict(int)
    for compDescr, count in AmmoIterator(ammo1):
        diff[abs(compDescr)] += count

    for compDescr, count in AmmoIterator(ammo2):
        diff[abs(compDescr)] -= count

    return diff


def getEquipmentsDiff(eqs1, eqs2):
    diff = collections.defaultdict(int)
    for eqCompDescr in eqs1:
        if eqCompDescr != 0:
            diff[abs(eqCompDescr)] += 1

    for eqCompDescr in eqs2:
        if eqCompDescr != 0:
            diff[abs(eqCompDescr)] -= 1

    return diff


def currentWeekPlayDaysCount(curTime, newDayStart, newWeekStart):
    curTime += newDayStart
    wday = time.gmtime(curTime).tm_wday + 1
    curWeekPlayDaysCnt = wday - newWeekStart
    if newWeekStart >= 0:
        if curWeekPlayDaysCnt == 0:
            curWeekPlayDaysCnt = 7
        elif curWeekPlayDaysCnt < 0:
            curWeekPlayDaysCnt += 7
    elif curWeekPlayDaysCnt == 8:
        curWeekPlayDaysCnt = 1
    elif curWeekPlayDaysCnt > 8:
        curWeekPlayDaysCnt -= 7
    return curWeekPlayDaysCnt


def getIGRCustomization(igrCustomizationsLayout, vehInvID, cutName, accountIGRType, position, defID):
    if cutName == 'camouflage':
        default = (None, vehicles._CUSTOMIZATION_EPOCH, 0)
    elif cutName == 'emblem':
        default = (defID, vehicles._CUSTOMIZATION_EPOCH, 0)
    elif cutName == 'inscription':
        default = (None,
         vehicles._CUSTOMIZATION_EPOCH,
         0,
         0)
    else:
        assert False
    vehInfo = igrCustomizationsLayout.get(vehInvID, None)
    if vehInfo is None:
        return default
    else:
        igrTypeInfo = vehInfo.get(accountIGRType, None)
        if igrTypeInfo is None:
            return default
        customInfo = igrTypeInfo.get(cutName, None)
        return default if customInfo is None else customInfo.get(position, default)


def getIGRCustomizedVehCompDescr(igrCustomizationsLayout, vehInvID, accountIGRType, vehCompDescr):
    if accountIGRType == IGR_TYPE.NONE:
        return vehCompDescr
    else:
        vehDescr = vehicles.VehicleDescr(vehCompDescr)
        defID = vehDescr.type.defaultPlayerEmblemID
        for propName, positions in (('playerInscriptions', 4), ('playerEmblems', 4), ('camouflages', 3)):
            propValue = getattr(vehDescr, propName, None)
            if propValue is None:
                continue
            for pos in range(0, positions):
                if propName == 'playerEmblems':
                    data = getIGRCustomization(igrCustomizationsLayout, vehInvID, 'emblem', accountIGRType, pos, defID)
                    if data[0] != defID:
                        vehDescr.setPlayerEmblem(pos, *data)
                if propName == 'playerInscriptions':
                    data = getIGRCustomization(igrCustomizationsLayout, vehInvID, 'inscription', accountIGRType, pos, None)
                    if data[0] is not None:
                        vehDescr.setPlayerInscription(pos, *data)
                if propName == 'camouflages':
                    data = getIGRCustomization(igrCustomizationsLayout, vehInvID, 'camouflage', accountIGRType, pos, None)
                    if data[0] is not None:
                        vehDescr.setCamouflage(pos, *data)

        return vehDescr.makeCompactDescr()