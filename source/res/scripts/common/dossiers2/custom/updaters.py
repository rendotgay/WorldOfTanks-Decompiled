# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/dossiers2/custom/updaters.py
# Compiled at: 2014-01-22 09:06:14
from dossiers2.common.updater_utils import *
ACCOUNT_DOSSIER_VERSION = 68
VEHICLE_DOSSIER_VERSION = 69
TANKMAN_DOSSIER_VERSION = 66

def __updateFromAccountDossier1(compDescr):
    import dossiers1
    d1 = dossiers1.getAccountDossierDescr(compDescr)
    d1.expand()
    import dossiers2
    d2 = dossiers2.getAccountDossierDescr()
    total = d2.expand('total')
    total.eventsEnabled = False
    for record in ['creationTime',
     'lastBattleTime',
     'battleLifeTime',
     'treesCut',
     'mileage']:
        total[record] = d1[record]

    a15x15 = d2.expand('a15x15')
    a15x15.eventsEnabled = False
    for record in ['xp',
     'battlesCount',
     'wins',
     'winAndSurvived',
     'losses',
     'survivedBattles',
     'frags',
     'frags8p',
     'shots',
     'hits',
     'spotted',
     'damageDealt',
     'damageReceived',
     'capturePoints',
     'droppedCapturePoints',
     'xpBefore8_8',
     'battlesCountBefore8_8']:
        a15x15[record] = d1[record]

    a15x15_2 = d2.expand('a15x15_2')
    a15x15_2.eventsEnabled = False
    for record in ['originalXP',
     'damageAssistedTrack',
     'damageAssistedRadio',
     'shotsReceived',
     'noDamageShotsReceived',
     'piercedReceived',
     'heHitsReceived',
     'he_hits',
     'pierced']:
        a15x15_2[record] = d1[record]

    if d1['clan/battlesCount'] > 0:
        clan = d2.expand('clan')
        clan.eventsEnabled = False
        for record in ['xp',
         'battlesCount',
         'wins',
         'losses',
         'survivedBattles',
         'frags',
         'shots',
         'hits',
         'spotted',
         'damageDealt',
         'damageReceived',
         'capturePoints',
         'droppedCapturePoints']:
            clan[record] = d1['clan/%s' % record]

        clan['xpBefore8_9'] = clan['xp']
        clan['battlesCountBefore8_9'] = clan['battlesCount']
    if d1['company/battlesCount'] > 0:
        company = d2.expand('company')
        company.eventsEnabled = False
        for record in ['xp',
         'battlesCount',
         'wins',
         'losses',
         'survivedBattles',
         'frags',
         'shots',
         'hits',
         'spotted',
         'damageDealt',
         'damageReceived',
         'capturePoints',
         'droppedCapturePoints']:
            company[record] = d1['company/%s' % record]

        company['xpBefore8_9'] = company['xp']
        company['battlesCountBefore8_9'] = company['battlesCount']
    max15x15 = d2.expand('max15x15')
    max15x15.eventsEnabled = False
    for record in ['maxFrags',
     'maxXP',
     'maxXPVehicle',
     'maxFragsVehicle']:
        max15x15[record] = d1[record]

    achievements = d2.expand('achievements')
    achievements.eventsEnabled = False
    for record in ['fragsBeast',
     'sniperSeries',
     'maxSniperSeries',
     'invincibleSeries',
     'maxInvincibleSeries',
     'diehardSeries',
     'maxDiehardSeries',
     'killingSeries',
     'fragsSinai',
     'maxKillingSeries',
     'piercingSeries',
     'maxPiercingSeries',
     'battleHeroes',
     'warrior',
     'invader',
     'sniper',
     'defender',
     'steelwall',
     'supporter',
     'scout',
     'evileye',
     'medalKay',
     'medalCarius',
     'medalKnispel',
     'medalPoppel',
     'medalAbrams',
     'medalLeClerc',
     'medalLavrinenko',
     'medalEkins',
     'medalWittmann',
     'medalOrlik',
     'medalOskin',
     'medalHalonen',
     'medalBurda',
     'medalBillotte',
     'medalKolobanov',
     'medalFadin',
     'medalRadleyWalters',
     'medalBrunoPietro',
     'medalTarczay',
     'medalPascucci',
     'medalDumitru',
     'medalLehvaslaiho',
     'medalNikolas',
     'medalLafayettePool',
     'sinai',
     'heroesOfRassenay',
     'beasthunter',
     'mousebane',
     'tankExpertStrg',
     'titleSniper',
     'invincible',
     'diehard',
     'raider',
     'handOfDeath',
     'armorPiercer',
     'kamikaze',
     'lumberjack',
     'medalBrothersInArms',
     'medalCrucialContribution',
     'medalDeLanglade',
     'medalTamadaYoshio',
     'bombardier',
     'huntsman',
     'alaric',
     'sturdy',
     'ironMan',
     'luckyDevil',
     'pattonValley',
     'fragsPatton',
     'mechanicEngineerStrg']:
        achievements[record] = d1[record]

    vehTypeFrags = d2.expand('vehTypeFrags')
    vehTypeFrags.eventsEnabled = False
    for vehTypeCompDescr, frags in d1['vehTypeFrags'].iteritems():
        vehTypeFrags[vehTypeCompDescr] = frags

    a15x15Cut = d2.expand('a15x15Cut')
    a15x15Cut.eventsEnabled = False
    for vehTypeCompDescr, cut in d1['a15x15Cut'].iteritems():
        a15x15Cut[vehTypeCompDescr] = cut

    rareAchievements = d2.expand('rareAchievements')
    rareAchievements.eventsEnabled = False
    for achievement in d1['rareAchievements']:
        rareAchievements.append(achievement)

    return (ACCOUNT_DOSSIER_VERSION, d2.makeCompDescr())


def __updateFromVehicleDossier1(compDescr):
    import dossiers1
    d1 = dossiers1.getVehicleDossierDescr(compDescr)
    d1.expand()
    import dossiers2
    d2 = dossiers2.getVehicleDossierDescr()
    total = d2.expand('total')
    total.eventsEnabled = False
    for record in ['creationTime',
     'lastBattleTime',
     'battleLifeTime',
     'treesCut',
     'mileage']:
        total[record] = d1[record]

    a15x15 = d2.expand('a15x15')
    a15x15.eventsEnabled = False
    for record in ['xp',
     'battlesCount',
     'wins',
     'winAndSurvived',
     'losses',
     'survivedBattles',
     'frags',
     'frags8p',
     'shots',
     'hits',
     'spotted',
     'damageDealt',
     'damageReceived',
     'capturePoints',
     'droppedCapturePoints',
     'xpBefore8_8',
     'battlesCountBefore8_8']:
        a15x15[record] = d1[record]

    a15x15_2 = d2.expand('a15x15_2')
    a15x15_2.eventsEnabled = False
    for record in ['originalXP',
     'damageAssistedTrack',
     'damageAssistedRadio',
     'shotsReceived',
     'noDamageShotsReceived',
     'piercedReceived',
     'heHitsReceived',
     'he_hits',
     'pierced']:
        a15x15_2[record] = d1[record]

    if d1['clan/battlesCount'] > 0:
        clan = d2.expand('clan')
        clan.eventsEnabled = False
        for record in ['xp',
         'battlesCount',
         'wins',
         'losses',
         'survivedBattles',
         'frags',
         'shots',
         'hits',
         'spotted',
         'damageDealt',
         'damageReceived',
         'capturePoints',
         'droppedCapturePoints']:
            clan[record] = d1['clan/%s' % record]

        clan['xpBefore8_9'] = clan['xp']
        clan['battlesCountBefore8_9'] = clan['battlesCount']
    if d1['company/battlesCount'] > 0:
        company = d2.expand('company')
        company.eventsEnabled = False
        for record in ['xp',
         'battlesCount',
         'wins',
         'losses',
         'survivedBattles',
         'frags',
         'shots',
         'hits',
         'spotted',
         'damageDealt',
         'damageReceived',
         'capturePoints',
         'droppedCapturePoints']:
            company[record] = d1['company/%s' % record]

        company['xpBefore8_9'] = company['xp']
        company['battlesCountBefore8_9'] = company['battlesCount']
    max15x15 = d2.expand('max15x15')
    max15x15.eventsEnabled = False
    for record in ['maxFrags', 'maxXP']:
        max15x15[record] = d1[record]

    achievements = d2.expand('achievements')
    achievements.eventsEnabled = False
    for record in ['fragsBeast',
     'sniperSeries',
     'maxSniperSeries',
     'invincibleSeries',
     'maxInvincibleSeries',
     'diehardSeries',
     'maxDiehardSeries',
     'killingSeries',
     'fragsSinai',
     'maxKillingSeries',
     'piercingSeries',
     'maxPiercingSeries',
     'battleHeroes',
     'warrior',
     'invader',
     'sniper',
     'defender',
     'steelwall',
     'supporter',
     'scout',
     'evileye',
     'medalKay',
     'medalCarius',
     'medalKnispel',
     'medalPoppel',
     'medalAbrams',
     'medalLeClerc',
     'medalLavrinenko',
     'medalEkins',
     'medalWittmann',
     'medalOrlik',
     'medalOskin',
     'medalHalonen',
     'medalBurda',
     'medalBillotte',
     'medalKolobanov',
     'medalFadin',
     'medalRadleyWalters',
     'medalBrunoPietro',
     'medalTarczay',
     'medalPascucci',
     'medalDumitru',
     'medalLehvaslaiho',
     'medalNikolas',
     'medalLafayettePool',
     'sinai',
     'heroesOfRassenay',
     'beasthunter',
     'mousebane',
     'tankExpertStrg',
     'titleSniper',
     'invincible',
     'diehard',
     'raider',
     'handOfDeath',
     'armorPiercer',
     'kamikaze',
     'lumberjack',
     'medalBrothersInArms',
     'medalCrucialContribution',
     'medalDeLanglade',
     'medalTamadaYoshio',
     'bombardier',
     'huntsman',
     'alaric',
     'sturdy',
     'ironMan',
     'luckyDevil',
     'pattonValley',
     'fragsPatton',
     'markOfMastery']:
        achievements[record] = d1[record]

    vehTypeFrags = d2.expand('vehTypeFrags')
    vehTypeFrags.eventsEnabled = False
    for vehTypeCompDescr, frags in d1['vehTypeFrags'].iteritems():
        vehTypeFrags[vehTypeCompDescr] = frags

    return (VEHICLE_DOSSIER_VERSION, d2.makeCompDescr())


def __updateFromTankmanDossier1(compDescr):
    import dossiers1
    d1 = dossiers1.getTankmanDossierDescr(compDescr)
    d1.expand()
    import dossiers2
    d2 = dossiers2.getTankmanDossierDescr()
    total = d2.expand('total')
    total.eventsEnabled = False
    total['battlesCount'] = d1['battlesCount']
    achievements = d2.expand('achievements')
    achievements.eventsEnabled = False
    for record in ['warrior',
     'invader',
     'sniper',
     'defender',
     'steelwall',
     'supporter',
     'scout',
     'evileye',
     'medalWittmann',
     'medalOrlik',
     'medalOskin',
     'medalHalonen',
     'medalBurda',
     'medalBillotte',
     'medalKolobanov',
     'medalFadin',
     'medalRadleyWalters',
     'medalBrunoPietro',
     'medalTarczay',
     'medalPascucci',
     'medalDumitru',
     'medalLehvaslaiho',
     'medalNikolas',
     'medalLafayettePool',
     'heroesOfRassenay',
     'medalDeLanglade',
     'medalTamadaYoshio']:
        achievements[record] = d1[record]

    return (TANKMAN_DOSSIER_VERSION, d2.makeCompDescr())


def __updateFromAccountDossier64(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'a15x15Cut',
     'rareAchievements']
    a15x15packing = {'creationTime': (0, 'I'),
     'battleLifeTime': (8, 'I'),
     'lastBattleTime': (4, 'I')}
    a15x15_2packing = {'mileage': (38, 'I'),
     'treesCut': (36, 'H')}
    achievementsPacking = {'maxXPVehicle': (136, 'I'),
     'maxFrags': (0, 'B'),
     'maxXP': (1, 'H'),
     'winAndSurvived': (3, 'I'),
     'maxFragsVehicle': (140, 'I'),
     'frags8p': (7, 'I')}
    totalLayout = [('creationTime', 'I'),
     ('lastBattleTime', 'I'),
     ('battleLifeTime', 'I'),
     ('treesCut', 'H'),
     ('mileage', 'I')]
    max15x15Layout = [('maxXP', 'H'),
     ('maxFrags', 'B'),
     ('maxDamage', 'H'),
     ('maxXPVehicle', 'I'),
     ('maxFragsVehicle', 'I'),
     ('maxDamageVehicle', 'I')]
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    totalDefaults = getStaticSizeBlockRecordValues(updateCtx, 'a15x15', a15x15packing)
    totalDefaults.update(getStaticSizeBlockRecordValues(updateCtx, 'a15x15_2', a15x15_2packing))
    if bool(totalDefaults):
        blockFormat, blockValues = getNewStaticSizeBlockValues(totalLayout, totalDefaults)
    else:
        blockFormat, blockValues = ('', None)
    addBlock(updateCtx, 'total', blockFormat, blockValues)
    removeRecords(updateCtx, 'a15x15', a15x15packing)
    removeRecords(updateCtx, 'a15x15_2', a15x15_2packing)
    addBlock(updateCtx, 'a7x7Cut')
    achievementsValues = getStaticSizeBlockRecordValues(updateCtx, 'achievements', achievementsPacking)
    addRecords(updateCtx, 'a15x15', [('winAndSurvived', 'I'), ('frags8p', 'I')], achievementsValues)
    addRecords(updateCtx, 'a7x7', [('winAndSurvived', 'I'), ('frags8p', 'I')], {})
    if bool(achievementsValues):
        blockFormat, blockValues = getNewStaticSizeBlockValues(max15x15Layout, achievementsValues)
    else:
        blockFormat, blockValues = ('', None)
    addBlock(updateCtx, 'max15x15', blockFormat, blockValues)
    addBlock(updateCtx, 'max7x7')
    removeRecords(updateCtx, 'achievements', achievementsPacking)
    setVersion(updateCtx, 65)
    return (65, updateCtx['dossierCompDescr'])


def __updateFromAccountDossier65(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'a15x15Cut',
     'rareAchievements',
     'total',
     'a7x7Cut',
     'max15x15',
     'max7x7']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements', [('sniper2', 'H'), ('mainGun', 'H')], {})
    setVersion(updateCtx, 66)
    return (66, updateCtx['dossierCompDescr'])


def __updateFromAccountDossier66(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'a15x15Cut',
     'rareAchievements',
     'total',
     'a7x7Cut',
     'max15x15',
     'max7x7']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    blockFormat = '<' + 'HHHHHHHH'
    blockValues = [0] * 8
    addBlock(updateCtx, 'achievements7x7', blockFormat, blockValues)
    setVersion(updateCtx, 67)
    return (67, updateCtx['dossierCompDescr'])


def __updateFromAccountDossier67(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'a15x15Cut',
     'rareAchievements',
     'total',
     'a7x7Cut',
     'max15x15',
     'max7x7',
     'achievements7x7']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements7x7', [('tacticalBreakthrough', 'B')], {'tacticalBreakthrough': 0})
    setVersion(updateCtx, 68)
    return (68, updateCtx['dossierCompDescr'])


def __updateFromVehicleDossier64(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags']
    a15x15packing = {'creationTime': (0, 'I'),
     'battleLifeTime': (8, 'I'),
     'lastBattleTime': (4, 'I')}
    a15x15_2packing = {'mileage': (38, 'I'),
     'treesCut': (36, 'H')}
    achievementsPacking = {'maxFrags': (0, 'B'),
     'maxXP': (1, 'H'),
     'winAndSurvived': (3, 'I'),
     'frags8p': (7, 'I')}
    totalLayout = [('creationTime', 'I'),
     ('lastBattleTime', 'I'),
     ('battleLifeTime', 'I'),
     ('treesCut', 'H'),
     ('mileage', 'I')]
    max15x15Layout = [('maxXP', 'H'), ('maxFrags', 'B'), ('maxDamage', 'H')]
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    totalDefaults = getStaticSizeBlockRecordValues(updateCtx, 'a15x15', a15x15packing)
    totalDefaults.update(getStaticSizeBlockRecordValues(updateCtx, 'a15x15_2', a15x15_2packing))
    if bool(totalDefaults):
        blockFormat, blockValues = getNewStaticSizeBlockValues(totalLayout, totalDefaults)
    else:
        blockFormat, blockValues = ('', None)
    addBlock(updateCtx, 'total', blockFormat, blockValues)
    removeRecords(updateCtx, 'a15x15', a15x15packing)
    removeRecords(updateCtx, 'a15x15_2', a15x15_2packing)
    achievementsValues = getStaticSizeBlockRecordValues(updateCtx, 'achievements', achievementsPacking)
    addRecords(updateCtx, 'a15x15', [('winAndSurvived', 'I'), ('frags8p', 'I')], achievementsValues)
    addRecords(updateCtx, 'a7x7', [('winAndSurvived', 'I'), ('frags8p', 'I')], {})
    if bool(achievementsValues):
        blockFormat, blockValues = getNewStaticSizeBlockValues(max15x15Layout, achievementsValues)
    else:
        blockFormat, blockValues = ('', None)
    addBlock(updateCtx, 'max15x15', blockFormat, blockValues)
    addBlock(updateCtx, 'max7x7')
    removeRecords(updateCtx, 'achievements', achievementsPacking)
    setVersion(updateCtx, 65)
    return (65, updateCtx['dossierCompDescr'])


def __updateFromTankmanDossier64(compDescr):
    blocksLayout = ['total', 'achievements']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements', [('huntsman', 'H')], {})
    setVersion(updateCtx, 65)
    return (65, updateCtx['dossierCompDescr'])


def __updateFromTankmanDossier65(compDescr):
    blocksLayout = ['total', 'achievements']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements', [('sniper2', 'H'), ('mainGun', 'H')], {})
    setVersion(updateCtx, 66)
    return (66, updateCtx['dossierCompDescr'])


def __updateFromVehicleDossier65(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'total',
     'max15x15',
     'max7x7']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addBlock(updateCtx, 'playerInscriptions')
    addBlock(updateCtx, 'playerEmblems')
    addBlock(updateCtx, 'camouflages')
    addBlock(updateCtx, 'compensation')
    setVersion(updateCtx, 66)
    return (66, updateCtx['dossierCompDescr'])


def __updateFromVehicleDossier66(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'total',
     'max15x15',
     'max7x7',
     'playerInscriptions',
     'playerEmblems',
     'camouflages',
     'compensation']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements', [('sniper2', 'H'), ('mainGun', 'H')], {})
    setVersion(updateCtx, 67)
    return (67, updateCtx['dossierCompDescr'])


def __updateFromVehicleDossier67(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'total',
     'max15x15',
     'max7x7',
     'playerInscriptions',
     'playerEmblems',
     'camouflages',
     'compensation']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    blockFormat = 'HHHHHHHH'
    blockValues = [0] * 8
    addBlock(updateCtx, 'achievements7x7', blockFormat, blockValues)
    setVersion(updateCtx, 68)
    return (68, updateCtx['dossierCompDescr'])


def __updateFromVehicleDossier68(compDescr):
    blocksLayout = ['a15x15',
     'a15x15_2',
     'clan',
     'clan2',
     'company',
     'company2',
     'a7x7',
     'achievements',
     'vehTypeFrags',
     'total',
     'max15x15',
     'max7x7',
     'playerInscriptions',
     'playerEmblems',
     'camouflages',
     'compensation',
     'achievements7x7']
    updateCtx = {'dossierCompDescr': compDescr,
     'blockSizeFormat': 'H',
     'versionFormat': 'H',
     'blocksLayout': blocksLayout}
    getHeader(updateCtx)
    addRecords(updateCtx, 'achievements7x7', [('tacticalBreakthrough', 'B')], {'tacticalBreakthrough': 0})
    setVersion(updateCtx, 69)
    return (69, updateCtx['dossierCompDescr'])


accountVersionUpdaters = {19: __updateFromAccountDossier1,
 20: __updateFromAccountDossier1,
 21: __updateFromAccountDossier1,
 22: __updateFromAccountDossier1,
 23: __updateFromAccountDossier1,
 24: __updateFromAccountDossier1,
 25: __updateFromAccountDossier1,
 26: __updateFromAccountDossier1,
 27: __updateFromAccountDossier1,
 28: __updateFromAccountDossier1,
 29: __updateFromAccountDossier1,
 30: __updateFromAccountDossier1,
 31: __updateFromAccountDossier1,
 32: __updateFromAccountDossier1,
 64: __updateFromAccountDossier64,
 65: __updateFromAccountDossier65,
 66: __updateFromAccountDossier66,
 67: __updateFromAccountDossier67}
vehicleVersionUpdaters = {17: __updateFromVehicleDossier1,
 18: __updateFromVehicleDossier1,
 19: __updateFromVehicleDossier1,
 20: __updateFromVehicleDossier1,
 21: __updateFromVehicleDossier1,
 22: __updateFromVehicleDossier1,
 23: __updateFromVehicleDossier1,
 24: __updateFromVehicleDossier1,
 25: __updateFromVehicleDossier1,
 26: __updateFromVehicleDossier1,
 27: __updateFromVehicleDossier1,
 28: __updateFromVehicleDossier1,
 29: __updateFromVehicleDossier1,
 64: __updateFromVehicleDossier64,
 65: __updateFromVehicleDossier65,
 66: __updateFromVehicleDossier66,
 67: __updateFromVehicleDossier67,
 68: __updateFromVehicleDossier68}
tankmanVersionUpdaters = {10: __updateFromTankmanDossier1,
 11: __updateFromTankmanDossier1,
 12: __updateFromTankmanDossier1,
 13: __updateFromTankmanDossier1,
 14: __updateFromTankmanDossier1,
 64: __updateFromTankmanDossier64,
 65: __updateFromTankmanDossier65}