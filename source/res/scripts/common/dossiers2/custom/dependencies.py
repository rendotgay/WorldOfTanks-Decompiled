# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/dossiers2/custom/dependencies.py
# Compiled at: 2014-01-13 05:36:02
from dossiers2.custom.config import RECORD_CONFIGS
from dossiers2.custom.cache import getCache
from dossiers2.custom.utils import getVehicleNationID
A15X15_STATS_DEPENDENCIES = {}

def _set_A15X15_STATS_DEPENDENCIES():
    global A15X15_STATS_DEPENDENCIES
    A15X15_STATS_DEPENDENCIES.update({'winAndSurvived': [_updateMedalAbrams],
     'frags': [_updateMedalCarius],
     'frags8p': [_updateMedalEkins],
     'damageDealt': [_updateMedalKnispel],
     'damageReceived': [_updateMedalKnispel],
     'spotted': [_updateMedalPoppel],
     'capturePoints': [_updateMedalLeClerc],
     'droppedCapturePoints': [_updateMedalLavrinenko]})


A7X7_STATS_DEPENDENCIES = {}

def _set_A7X7_STATS_DEPENDENCIES():
    global A7X7_STATS_DEPENDENCIES
    A7X7_STATS_DEPENDENCIES.update({'winAndSurvived': [_updateMedalAbrams],
     'frags': [_updateMedalCarius],
     'frags8p': [_updateMedalEkins],
     'damageDealt': [_updateMedalKnispel],
     'damageReceived': [_updateMedalKnispel],
     'spotted': [_updateMedalPoppel],
     'capturePoints': [_updateMedalLeClerc],
     'droppedCapturePoints': [_updateMedalLavrinenko]})


ACHIEVEMENT_DEPENDENCIES = {}

def _set_ACHIEVEMENT_DEPENDENCIES():
    global ACHIEVEMENT_DEPENDENCIES
    ACHIEVEMENT_DEPENDENCIES.update({'warrior': [_updateBattleHeroes],
     'invader': [_updateBattleHeroes],
     'sniper': [_updateBattleHeroes],
     'defender': [_updateBattleHeroes],
     'steelwall': [_updateBattleHeroes],
     'supporter': [_updateBattleHeroes],
     'scout': [_updateBattleHeroes],
     'evileye': [_updateBattleHeroes],
     'battleHeroes': [_updateMedalKay],
     'fragsBeast': [_updateBeasthunter],
     'fragsSinai': [_updateSinai],
     'fragsPatton': [_updatePattonValley],
     'sniperSeries': [_updateMaxSniperSeries],
     'maxSniperSeries': [_updateTitleSniper],
     'invincibleSeries': [_updateMaxInvincibleSeries],
     'maxInvincibleSeries': [_updateInvincible],
     'diehardSeries': [_updateMaxDiehardSeries],
     'maxDiehardSeries': [_updateDiehard],
     'killingSeries': [_updateMaxKillingSeries],
     'maxKillingSeries': [_updateHandOfDeath],
     'piercingSeries': [_updateMaxPiercingSeries],
     'maxPiercingSeries': [_updateArmorPiercer],
     'sniper2': [_updateBattleHeroes],
     'mainGun': [_updateBattleHeroes]})


ACHIEVEMENT7X7_DEPENDENCIES = {}

def _set_ACHIEVEMENT7X7_DEPENDENCIES():
    global ACHIEVEMENT7X7_DEPENDENCIES
    ACHIEVEMENT7X7_DEPENDENCIES.update({'wolfAmongSheep': [_updateWolfAmongSheepMedal],
     'geniusForWar': [_updateGeniusForWarMedal],
     'tacticalBreakthroughSeries': [_updateTacticalBreakthroughSeries],
     'maxTacticalBreakthroughSeries': [_updateTacticalBreakthrough]})


VEH_TYPE_FRAGS_DEPENDENCIES = {}

def _set_VEH_TYPE_FRAGS_DEPENDENCIES():
    global VEH_TYPE_FRAGS_DEPENDENCIES
    cache = getCache()
    VEH_TYPE_FRAGS_DEPENDENCIES.update({cache['mausTypeCompDescr']: [_updateMousebane],
     '_insert_': [_updateTankExpert]})


def _updateMedalCarius(dossierDescr, dossierBlockDescr, key, value, prevValue):
    frags = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            frags += dossierDescr[block]['frags']

    medalCariusCfg = RECORD_CONFIGS['medalCarius']
    maxMedalClass = len(medalCariusCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if frags >= medalCariusCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalCarius']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalCarius'] = medalClass


def _updateMedalKnispel(dossierDescr, dossierBlockDescr, key, value, prevValue):
    damage = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            damage += dossierDescr[block]['damageDealt']
            damage += dossierDescr[block]['damageReceived']

    medalKnispelCfg = RECORD_CONFIGS['medalKnispel']
    maxMedalClass = len(medalKnispelCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if damage >= medalKnispelCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalKnispel']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalKnispel'] = medalClass


def _updateMedalPoppel(dossierDescr, dossierBlockDescr, key, value, prevValue):
    spotted = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            spotted += dossierDescr[block]['spotted']

    medalPoppelCfg = RECORD_CONFIGS['medalPoppel']
    maxMedalClass = len(medalPoppelCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if spotted >= medalPoppelCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalPoppel']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalPoppel'] = medalClass


def _updateMedalLeClerc(dossierDescr, dossierBlockDescr, key, value, prevValue):
    capturePoints = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            capturePoints += dossierDescr[block]['capturePoints']

    medalLeClercCfg = RECORD_CONFIGS['medalLeClerc']
    maxMedalClass = len(medalLeClercCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if capturePoints >= medalLeClercCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalLeClerc']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalLeClerc'] = medalClass


def _updateMedalLavrinenko(dossierDescr, dossierBlockDescr, key, value, prevValue):
    droppedCapturePoints = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            droppedCapturePoints += dossierDescr[block]['droppedCapturePoints']

    medalLavrinenkoCfg = RECORD_CONFIGS['medalLavrinenko']
    maxMedalClass = len(medalLavrinenkoCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if droppedCapturePoints >= medalLavrinenkoCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalLavrinenko']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalLavrinenko'] = medalClass


def _updateBattleHeroes(dossierDescr, dossierBlockDescr, key, value, prevValue):
    dossierBlockDescr['battleHeroes'] += value - prevValue


def _updateMedalKay(dossierDescr, dossierBlockDescr, key, value, prevValue):
    medalKayCfg = RECORD_CONFIGS['medalKay']
    maxMedalClass = len(medalKayCfg)
    battleHeroes = dossierBlockDescr['battleHeroes']
    for medalClass in xrange(1, maxMedalClass + 1):
        if battleHeroes >= medalKayCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierBlockDescr['medalKay']
    if curClass == 0 or curClass > medalClass:
        dossierBlockDescr['medalKay'] = medalClass


def _updateMedalAbrams(dossierDescr, dossierBlockDescr, key, value, prevValue):
    winAndSurvived = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            winAndSurvived += dossierDescr[block]['winAndSurvived']

    medalAbramsCfg = RECORD_CONFIGS['medalAbrams']
    winAndSurvived = dossierBlockDescr['winAndSurvived']
    maxMedalClass = len(medalAbramsCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if winAndSurvived >= medalAbramsCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalAbrams']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalAbrams'] = medalClass


def _updateMedalEkins(dossierDescr, dossierBlockDescr, key, value, prevValue):
    frags8p = 0
    for block in ('a15x15', 'a7x7'):
        if block in dossierDescr:
            frags8p += dossierDescr[block]['frags8p']

    medalEkinsCfg = RECORD_CONFIGS['medalEkins']
    maxMedalClass = len(medalEkinsCfg)
    for medalClass in xrange(1, maxMedalClass + 1):
        if frags8p >= medalEkinsCfg[maxMedalClass - medalClass]:
            break
    else:
        return

    curClass = dossierDescr['achievements']['medalEkins']
    if curClass == 0 or curClass > medalClass:
        dossierDescr['achievements']['medalEkins'] = medalClass


def _updateBeasthunter(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minFrags = RECORD_CONFIGS['beasthunter']
    beastFrags = dossierBlockDescr['fragsBeast']
    medals, series = divmod(beastFrags, minFrags)
    if dossierBlockDescr['beasthunter'] != medals:
        dossierBlockDescr['beasthunter'] = medals


def _updateSinai(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minFrags = RECORD_CONFIGS['sinai']
    sinaiFrags = dossierBlockDescr['fragsSinai']
    medals, series = divmod(sinaiFrags, minFrags)
    if dossierBlockDescr['sinai'] != medals:
        dossierBlockDescr['sinai'] = medals


def _updatePattonValley(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minFrags = RECORD_CONFIGS['pattonValley']
    fragsPatton = dossierBlockDescr['fragsPatton']
    medals, series = divmod(fragsPatton, minFrags)
    if dossierBlockDescr['pattonValley'] != medals:
        dossierBlockDescr['pattonValley'] = medals


def _updateMaxSniperSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxSniperSeries = dossierBlockDescr['maxSniperSeries']
    if dossierBlockDescr['sniperSeries'] > maxSniperSeries:
        dossierBlockDescr['maxSniperSeries'] = dossierBlockDescr['sniperSeries']


def _updateTitleSniper(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minLength = RECORD_CONFIGS['titleSniper']
    if dossierBlockDescr['maxSniperSeries'] >= minLength:
        dossierBlockDescr['titleSniper'] = 1
        dossierDescr.addPopUp('achievements', 'titleSniper', 1)


def _updateMaxInvincibleSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxInvincibleSeries = dossierBlockDescr['maxInvincibleSeries']
    if dossierBlockDescr['invincibleSeries'] > maxInvincibleSeries:
        dossierBlockDescr['maxInvincibleSeries'] = dossierBlockDescr['invincibleSeries']


def _updateInvincible(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minLength = RECORD_CONFIGS['invincible']
    if dossierBlockDescr['maxInvincibleSeries'] >= minLength:
        dossierBlockDescr['invincible'] = 1
        dossierDescr.addPopUp('achievements', 'invincible', 1)


def _updateMaxDiehardSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxDiehardSeries = dossierBlockDescr['maxDiehardSeries']
    if dossierBlockDescr['diehardSeries'] > maxDiehardSeries:
        dossierBlockDescr['maxDiehardSeries'] = dossierBlockDescr['diehardSeries']


def _updateDiehard(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minLength = RECORD_CONFIGS['diehard']
    if dossierBlockDescr['maxDiehardSeries'] >= minLength:
        dossierBlockDescr['diehard'] = 1
        dossierDescr.addPopUp('achievements', 'diehard', 1)


def _updateMaxKillingSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxKillingSeries = dossierBlockDescr['maxKillingSeries']
    if dossierBlockDescr['killingSeries'] > maxKillingSeries:
        dossierBlockDescr['maxKillingSeries'] = dossierBlockDescr['killingSeries']


def _updateHandOfDeath(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minLength = RECORD_CONFIGS['handOfDeath']
    if dossierBlockDescr['maxKillingSeries'] >= minLength:
        dossierBlockDescr['handOfDeath'] = 1
        dossierDescr.addPopUp('achievements', 'handOfDeath', 1)


def _updateMaxPiercingSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxPiercingSeries = dossierBlockDescr['maxPiercingSeries']
    if dossierBlockDescr['piercingSeries'] > maxPiercingSeries:
        dossierBlockDescr['maxPiercingSeries'] = dossierBlockDescr['piercingSeries']


def _updateArmorPiercer(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minLength = RECORD_CONFIGS['armorPiercer']
    if dossierBlockDescr['maxPiercingSeries'] >= minLength:
        dossierBlockDescr['armorPiercer'] = 1
        dossierDescr.addPopUp('achievements', 'armorPiercer', 1)


def _updateMousebane(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minFrags = RECORD_CONFIGS['mousebane']
    medals, series = divmod(value, minFrags)
    if dossierDescr['achievements']['mousebane'] != medals:
        dossierDescr['achievements']['mousebane'] = medals


def _updateTankExpert(dossierDescr, dossierBlockDescr, key, value):
    cache = getCache()
    killedVehTypes = set(dossierBlockDescr.iterkeys())
    vehiclesInTrees = cache['vehiclesInTrees']
    if key not in vehiclesInTrees:
        return
    if not bool(vehiclesInTrees - killedVehTypes):
        dossierDescr['achievements']['tankExpert'] = True
        dossierDescr.addPopUp('achievements', 'tankExpert', True)
    nationID = getVehicleNationID(key)
    if not bool(cache['vehiclesInTreesByNation'][nationID] - killedVehTypes):
        record = ''.join(['tankExpert', str(nationID)])
        dossierDescr['achievements'][record] = True
        dossierDescr.addPopUp('achievements', record, True)


def _updateWolfAmongSheepMedal(dossierDescr, dossierBlockDescr, key, value, prevValue):
    amountRequired = RECORD_CONFIGS['wolfAmongSheepMedal']
    amountAchieved = dossierDescr['achievements7x7']['wolfAmongSheep']
    if amountAchieved >= amountRequired:
        medals, amountLeft = divmod(amountAchieved, amountRequired)
        dossierDescr['achievements7x7']['wolfAmongSheepMedal'] += medals
        dossierDescr['achievements7x7']['wolfAmongSheep'] = amountLeft


def _updateGeniusForWarMedal(dossierDescr, dossierBlockDescr, key, value, prevValue):
    amountRequired = RECORD_CONFIGS['geniusForWarMedal']
    amountAchieved = dossierDescr['achievements7x7']['geniusForWar']
    if amountAchieved >= amountRequired:
        medals, amountLeft = divmod(amountAchieved, amountRequired)
        dossierDescr['achievements7x7']['geniusForWarMedal'] += medals
        dossierDescr['achievements7x7']['geniusForWar'] = amountLeft


def _updateTacticalBreakthroughSeries(dossierDescr, dossierBlockDescr, key, value, prevValue):
    maxTacticalBreakthroughSeries = dossierBlockDescr['maxTacticalBreakthroughSeries']
    if dossierBlockDescr['tacticalBreakthroughSeries'] > maxTacticalBreakthroughSeries:
        dossierBlockDescr['maxTacticalBreakthroughSeries'] = dossierBlockDescr['tacticalBreakthroughSeries']


def _updateTacticalBreakthrough(dossierDescr, dossierBlockDescr, key, value, prevValue):
    minWins = RECORD_CONFIGS['tacticalBreakthrough']
    if dossierBlockDescr['maxTacticalBreakthroughSeries'] >= minWins:
        dossierBlockDescr['tacticalBreakthrough'] = 1
        dossierDescr.addPopUp('achievements7x7', 'tacticalBreakthrough', 1)


def init():
    _set_A15X15_STATS_DEPENDENCIES()
    _set_A7X7_STATS_DEPENDENCIES()
    _set_ACHIEVEMENT_DEPENDENCIES()
    _set_ACHIEVEMENT7X7_DEPENDENCIES()
    _set_VEH_TYPE_FRAGS_DEPENDENCIES()