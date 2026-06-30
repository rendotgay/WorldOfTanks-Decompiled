# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/gui_items/dossier/stats.py
# Compiled at: 2013-10-07 10:25:03
from abc import ABCMeta, abstractmethod
from collections import namedtuple
import nations
import constants
from debug_utils import LOG_DEBUG
from items import vehicles
from gui.shared.gui_items.dossier.achievements import MARK_OF_MASTERY

class _StatsBlockAbstract(object):

    @classmethod
    def _getAvgValue(cls, allOccursGetter, effectiveOccursGetter):
        return float(effectiveOccursGetter()) / allOccursGetter() if allOccursGetter() else 0


class _StatsBlock(_StatsBlockAbstract):
    __metaclass__ = ABCMeta

    def __init__(self, dossier):
        self._stats = self._getStatsBlock(dossier)

    def getRecord(self, recordName):
        return self._stats[recordName]

    @abstractmethod
    def _getStatsBlock(self, dossier):
        raise NotImplemented

    def _getStat(self, statName):
        return self._stats[statName]


class _Stats2Block(_StatsBlockAbstract):
    __metaclass__ = ABCMeta

    def __init__(self, dossier):
        self._stats2 = self._getStats2Block(dossier)

    def getRecord(self, recordName):
        return self._stats2[recordName]

    @abstractmethod
    def _getStats2Block(self, dossier):
        raise NotImplemented

    def _getStat2(self, statName):
        return self._stats2[statName]


class _StatsMaxBlock(_StatsBlockAbstract):
    __metaclass__ = ABCMeta

    def __init__(self, dossier):
        self._statsMax = self._getStatsMaxBlock(dossier)

    def getRecord(self, recordName):
        return self._statsMax[recordName]

    @abstractmethod
    def _getStatsMaxBlock(self, dossier):
        raise NotImplemented

    def _getStatMax(self, statName):
        return self._statsMax[statName]


class _VehiclesStatsBlock(_StatsBlockAbstract):
    VehiclesDossiersCut = namedtuple('VehiclesDossiersCut', ','.join(['battlesCount',
     'wins',
     'markOfMastery',
     'xp']))

    def __init__(self, dossier):
        self._vehsList = {}
        for intCD, cut in self._getVehDossiersCut(dossier).iteritems():
            self._vehsList[intCD] = self._packVehicle(*cut)

    def getVehicles(self):
        return self._vehsList

    def getMarksOfMastery(self):
        result = [0] * len(MARK_OF_MASTERY.ALL())
        for vehTypeCompDescr, vehCut in self.getVehicles().iteritems():
            if vehCut.markOfMastery != 0:
                result[vehCut.markOfMastery - 1] += 1

        return result

    def getBattlesStats(self):
        vehsByType = dict(((t, 0) for t in vehicles.VEHICLE_CLASS_TAGS))
        vehsByNation = dict(((str(idx), 0) for idx, n in enumerate(nations.NAMES)))
        vehsByLevel = dict(((str(k), 0) for k in xrange(1, constants.MAX_VEHICLE_LEVEL + 1)))
        for vehTypeCompDescr, vehCut in self.getVehicles().iteritems():
            vehType = vehicles.getVehicleType(vehTypeCompDescr)
            vehsByNation[str(vehType.id[0])] += vehCut.battlesCount
            vehsByLevel[str(vehType.level)] += vehCut.battlesCount
            vehsByType[set(vehType.tags & vehicles.VEHICLE_CLASS_TAGS).pop()] += vehCut.battlesCount

        return (vehsByType, vehsByNation, vehsByLevel)

    def _packVehicle(self, battlesCount=0, wins=0, markOfMastery=None, xp=0):
        return self.VehiclesDossiersCut(battlesCount, wins, markOfMastery, xp)

    @abstractmethod
    def _getVehDossiersCut(self, dossier):
        raise NotImplemented


class _CommonStatsBlock(_StatsBlock):

    def getBattlesCount(self):
        return self._getStat('battlesCount')


class _MaxStatsBlock(_StatsMaxBlock):

    def getMaxXp(self):
        return self._getStatMax('maxXP')

    def getMaxFrags(self):
        return self._getStatMax('maxFrags')

    def getMaxDamage(self):
        return self._getStatMax('maxDamage')


class _MaxVehicleStatsBlock(_StatsMaxBlock):

    def getMaxXpVehicle(self):
        return self._getStatMax('maxXPVehicle')

    def getMaxFragsVehicle(self):
        return self._getStatMax('maxFragsVehicle')

    def getMaxDamageVehicle(self):
        return self._getStatMax('maxDamageVehicle')


class _BattleStatsBlock(_CommonStatsBlock):

    def getXP(self):
        return self._getStat('xp')

    def getWinsCount(self):
        return self._getStat('wins')

    def getLosses(self):
        return self._getStat('losses')

    def getSurvivedBattlesCount(self):
        return self._getStat('survivedBattles')

    def getDeathsCount(self):
        return self.getBattlesCount() - self.getSurvivedBattlesCount()

    def getFragsCount(self):
        return self._getStat('frags')

    def getShotsCount(self):
        return self._getStat('shots')

    def getHitsCount(self):
        return self._getStat('hits')

    def getSpottedEnemiesCount(self):
        return self._getStat('spotted')

    def getDamageDealt(self):
        return self._getStat('damageDealt')

    def getDamageReceived(self):
        return self._getStat('damageReceived')

    def getCapturePoints(self):
        return self._getStat('capturePoints')

    def getDroppedCapturePoints(self):
        return self._getStat('droppedCapturePoints')

    def getWinAndSurvived(self):
        return self._getStat('winAndSurvived')

    def getFrags8p(self):
        return self._getStat('frags8p')

    def getAvgDamage(self):
        return self._getAvgValue(self.getBattlesCount, self.getDamageDealt)

    def getAvgXP(self):
        return self._getAvgValue(self.getBattlesCount, self.getXP)

    def getAvgFrags(self):
        return self._getAvgValue(self.getBattlesCount, self.getFragsCount)

    def getAvgDamageDealt(self):
        return self._getAvgValue(self.getBattlesCount, self.getDamageDealt)

    def getAvgDamageReceived(self):
        return self._getAvgValue(self.getBattlesCount, self.getDamageReceived)

    def getAvgEnemiesSpotted(self):
        return self._getAvgValue(self.getBattlesCount, self.getSpottedEnemiesCount)

    def getHitsEfficiency(self):
        return self._getAvgValue(self.getShotsCount, self.getHitsCount)

    def getSurvivalEfficiency(self):
        return self._getAvgValue(self.getBattlesCount, self.getSurvivedBattlesCount)

    def getWinsEfficiency(self):
        return self._getAvgValue(self.getBattlesCount, self.getWinsCount)

    def getLossesEfficiency(self):
        return self._getAvgValue(self.getBattlesCount, lambda : self.getBattlesCount() - self.getWinsCount())

    def getFragsEfficiency(self):
        return self._getAvgValue(self.getDeathsCount, self.getFragsCount)

    def getDamageEfficiency(self):
        return self._getAvgValue(self.getDamageReceived, self.getDamageDealt)


class _Battle2StatsBlock(_Stats2Block):

    def getOriginalXP(self):
        return self._getStat2('originalXP')

    def getDamageAssistedTrack(self):
        return self._getStat2('damageAssistedTrack')

    def getDamageAssistedRadio(self):
        return self._getStat2('damageAssistedRadio')

    def getShotsReceived(self):
        return self._getStat2('shotsReceived')

    def getNoDamageShotsReceived(self):
        return self._getStat2('noDamageShotsReceived')

    def getPiercedReceived(self):
        return self._getStat2('piercedReceived')

    def getHeHitsReceived(self):
        return self._getStat2('heHitsReceived')

    def getHeHits(self):
        return self._getStat2('he_hits')

    def getPierced(self):
        return self._getStat2('pierced')


class _GlobalStatsBlock(_StatsBlock):

    def getCreationTime(self):
        return self._getStat('creationTime')

    def getLastBattleTime(self):
        return self._getStat('lastBattleTime')

    def getBattleLifeTime(self):
        return self._getStat('battleLifeTime')

    def getMileage(self):
        return self._getStat('mileage')

    def getTreesCut(self):
        return self._getStat('treesCut')


class _TotalStatsBlock(_BattleStatsBlock):

    def getXpBefore8_8(self):
        return self._getStat('xpBefore8_8')

    def getBattlesCountBefore8_8(self):
        return self._getStat('battlesCountBefore8_8')


class _Total2StatsBlock(_Battle2StatsBlock):
    pass


class _ClanStatsBlock(_BattleStatsBlock):

    def getXpBefore8_9(self):
        return self._getStat('xpBefore8_9')

    def getBattlesCountBefore8_9(self):
        return self._getStat('battlesCountBefore8_9')


class _Clan2StatsBlock(_Battle2StatsBlock):
    pass


class _CompanyStatsBlock(_BattleStatsBlock):

    def getXpBefore8_9(self):
        return self._getStat('xpBefore8_9')

    def getBattlesCountBefore8_9(self):
        return self._getStat('battlesCountBefore8_9')


class _Company2StatsBlock(_Battle2StatsBlock):
    pass


class GlobalStatsBlock(_GlobalStatsBlock):

    def __init__(self, dossier):
        _GlobalStatsBlock.__init__(self, dossier)

    def _getStatsBlock(self, dossier):
        return dossier['total']


class TotalStatsBlock(_TotalStatsBlock, _Total2StatsBlock, _MaxStatsBlock):

    def __init__(self, dossier):
        _TotalStatsBlock.__init__(self, dossier)
        _Total2StatsBlock.__init__(self, dossier)
        _MaxStatsBlock.__init__(self, dossier)

    def _getStatsBlock(self, dossier):
        return dossier['a15x15']

    def _getStats2Block(self, dossier):
        return dossier['a15x15_2']

    def _getStatsMaxBlock(self, dossier):
        return dossier['max15x15']


class AccountTotalStatsBlock(TotalStatsBlock, _VehiclesStatsBlock, _MaxVehicleStatsBlock):

    def __init__(self, dossier):
        TotalStatsBlock.__init__(self, dossier)
        _VehiclesStatsBlock.__init__(self, dossier)
        _MaxVehicleStatsBlock.__init__(self, dossier)

    def _getVehDossiersCut(self, dossier):
        return dossier['a15x15Cut']


class TankmanTotalStatsBlock(_CommonStatsBlock):

    def _getStatsBlock(self, dossier):
        return dossier['total']


class CompanyStatsBlock(_CompanyStatsBlock, _Company2StatsBlock):

    def __init__(self, dossier):
        _CompanyStatsBlock.__init__(self, dossier)
        _Company2StatsBlock.__init__(self, dossier)

    def _getStatsBlock(self, dossier):
        return dossier['company']

    def _getStats2Block(self, dossier):
        return dossier['company2']


class AccountCompanyStatsBlock(CompanyStatsBlock):

    def __init__(self, dossier):
        CompanyStatsBlock.__init__(self, dossier)


class ClanStatsBlock(_ClanStatsBlock, _Clan2StatsBlock):

    def __init__(self, dossier):
        _ClanStatsBlock.__init__(self, dossier)
        _Clan2StatsBlock.__init__(self, dossier)

    def _getStatsBlock(self, dossier):
        return dossier['clan']

    def _getStats2Block(self, dossier):
        return dossier['clan2']


class AccountClanStatsBlock(ClanStatsBlock):

    def __init__(self, dossier):
        ClanStatsBlock.__init__(self, dossier)


class Team7x7StatsBlock(_BattleStatsBlock, _Battle2StatsBlock, _MaxStatsBlock):

    def __init__(self, dossier):
        _BattleStatsBlock.__init__(self, dossier)
        _Battle2StatsBlock.__init__(self, dossier)
        _MaxStatsBlock.__init__(self, dossier)

    def _getStatsBlock(self, dossier):
        return dossier['a7x7']

    def _getStats2Block(self, dossier):
        return dossier['a7x7']

    def _getStatsMaxBlock(self, dossier):
        return dossier['max7x7']


class AccountTeam7x7StatsBlock(Team7x7StatsBlock, _VehiclesStatsBlock, _MaxVehicleStatsBlock):

    def __init__(self, dossier):
        Team7x7StatsBlock.__init__(self, dossier)
        _VehiclesStatsBlock.__init__(self, dossier)
        _MaxVehicleStatsBlock.__init__(self, dossier)

    def _getVehDossiersCut(self, dossier):
        return dossier['a7x7Cut']

    def _packVehicle(self, battlesCount=0, wins=0, xp=0, originalXP=0, damage=0, damageAssistedRadio=0, damageAssistedTrack=0):
        return self.VehiclesDossiersCut(battlesCount, wins, -1, xp)

    def getMarksOfMastery(self):
        pass

    def getBattlesStats(self):
        battlesTypesData = super(AccountTeam7x7StatsBlock, self).getBattlesStats()
        battlesByLevels = battlesTypesData[2]
        battlesByLevels['9'] = -1
        battlesByLevels['10'] = -1
        return battlesTypesData


class _DossierStats(object):
    __metaclass__ = ABCMeta

    @abstractmethod
    def _getDossierDescr(self):
        raise NotImplemented


class AccountDossierStats(_DossierStats):

    def getGlobalStats(self):
        return GlobalStatsBlock(self._getDossierDescr())

    def getTotalStats(self):
        return AccountTotalStatsBlock(self._getDossierDescr())

    def getClanStats(self):
        return AccountClanStatsBlock(self._getDossierDescr())

    def getCompanyStats(self):
        return AccountCompanyStatsBlock(self._getDossierDescr())

    def getTeam7x7Stats(self):
        return AccountTeam7x7StatsBlock(self._getDossierDescr())


class VehicleDossierStats(_DossierStats):

    def getGlobalStats(self):
        return GlobalStatsBlock(self._getDossierDescr())

    def getTotalStats(self):
        return TotalStatsBlock(self._getDossierDescr())

    def getClanStats(self):
        return ClanStatsBlock(self._getDossierDescr())

    def getCompanyStats(self):
        return CompanyStatsBlock(self._getDossierDescr())

    def getTeam7x7Stats(self):
        return Team7x7StatsBlock(self._getDossierDescr())


class TankmanDossierStats(_DossierStats):

    def getTotalStats(self):
        return TankmanTotalStatsBlock(self._getDossierDescr())