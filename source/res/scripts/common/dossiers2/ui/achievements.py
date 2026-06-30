# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/dossiers2/ui/achievements.py
# Compiled at: 2014-01-22 04:32:52
BATTLE_HERO_TEXTS = {'warrior': '#achievements:warrior',
 'invader': '#achievements:invader',
 'sniper': '#achievements:sniper',
 'defender': '#achievements:defender',
 'steelwall': '#achievements:steelwall',
 'supporter': '#achievements:supporter',
 'scout': '#achievements:scout',
 'evileye': '#achievements:evileye'}

class ACHIEVEMENT_TYPE:
    REPEATABLE = 'repeatable'
    CLASS = 'class'
    CUSTOM = 'custom'
    SERIES = 'series'
    SINGLE = 'single'


class ACHIEVEMENT_SECTION:
    EPIC = 'epic'
    BATTLE = 'battle'
    SPECIAL = 'special'
    CLASS = 'class'
    ACTION = 'action'
    MEMORIAL = 'memorial'
    GROUP = 'group'


_AT = ACHIEVEMENT_TYPE
_AS = ACHIEVEMENT_SECTION
DEFAULT_WEIGHT = -1

def _makeAchieve(aType, section, weight=DEFAULT_WEIGHT, recordFieldName=None, curRecordFiledName=None):
    return {'type': aType,
     'section': section,
     'record': recordFieldName,
     'curRecord': curRecordFiledName,
     'weight': weight}


ACHIEVEMENTS = {'geniusForWarMedal': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 1),
 'wolfAmongSheepMedal': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 2),
 'warrior': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 3),
 'mainGun': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 4),
 'supporter': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 5),
 'sniper2': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 6),
 'evileye': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 12),
 'steelwall': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 13),
 'defender': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 14),
 'invader': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 15),
 'scout': _makeAchieve(_AT.REPEATABLE, _AS.BATTLE, 16),
 'medalKay': _makeAchieve(_AT.CLASS, _AS.CLASS, 252, 'battleHeroes'),
 'medalCarius': _makeAchieve(_AT.CLASS, _AS.CLASS, 253, 'frags'),
 'medalEkins': _makeAchieve(_AT.CLASS, _AS.CLASS, 254, 'frags8p'),
 'medalKnispel': _makeAchieve(_AT.CLASS, _AS.CLASS, 255),
 'medalPoppel': _makeAchieve(_AT.CLASS, _AS.CLASS, 256, 'spotted'),
 'medalAbrams': _makeAchieve(_AT.CLASS, _AS.CLASS, 257, 'winAndSurvived'),
 'medalLeClerc': _makeAchieve(_AT.CLASS, _AS.CLASS, 258, 'capturePoints'),
 'medalLavrinenko': _makeAchieve(_AT.CLASS, _AS.CLASS, 259, 'droppedCapturePoints'),
 'markOfMastery': _makeAchieve(_AT.CLASS, _AS.CLASS),
 'heroesOfRassenay': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 7),
 'medalLafayettePool': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 8),
 'medalRadleyWalters': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 9),
 'huntsman': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 50),
 'medalKolobanov': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 54),
 'medalNikolas': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 55),
 'medalOskin': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 56),
 'medalLehvaslaiho': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 57),
 'medalOrlik': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 58),
 'medalHalonen': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 59),
 'medalTamadaYoshio': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 60),
 'medalBurda': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 61),
 'medalDumitru': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 62),
 'medalPascucci': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 63),
 'medalDeLanglade': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 64),
 'medalTarczay': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 69),
 'medalBrunoPietro': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 70),
 'medalBillotte': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 71),
 'medalFadin': _makeAchieve(_AT.REPEATABLE, _AS.EPIC, 73),
 'kamikaze': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 68),
 'raider': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 200),
 'bombardier': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 201),
 'mousebane': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 208),
 'pattonValley': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 209),
 'beasthunter': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 210),
 'sinai': _makeAchieve(_AT.REPEATABLE, _AS.SPECIAL, 211),
 'kingOfTheHill': _makeAchieve(_AT.REPEATABLE, _AS.MEMORIAL, 203),
 'ironMan': _makeAchieve(_AT.REPEATABLE, _AS.MEMORIAL, 205),
 'sturdy': _makeAchieve(_AT.REPEATABLE, _AS.MEMORIAL, 206),
 'luckyDevil': _makeAchieve(_AT.REPEATABLE, _AS.MEMORIAL, 207),
 'mechanicEngineer': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 214),
 'mechanicEngineer0': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 216),
 'mechanicEngineer1': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 217),
 'mechanicEngineer2': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 218),
 'mechanicEngineer3': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 219),
 'mechanicEngineer4': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 220),
 'mechanicEngineer5': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 221),
 'mechanicEngineer6': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 222),
 'mechanicEngineer7': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 223),
 'mechanicEngineer8': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 224),
 'mechanicEngineer9': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 225),
 'mechanicEngineer10': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 226),
 'mechanicEngineer11': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 227),
 'mechanicEngineer12': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 228),
 'mechanicEngineer13': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 229),
 'mechanicEngineer14': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 230),
 'tankExpert': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 215),
 'tankExpert0': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 231),
 'tankExpert1': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 232),
 'tankExpert2': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 233),
 'tankExpert3': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 234),
 'tankExpert4': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 235),
 'tankExpert5': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 236),
 'tankExpert6': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 237),
 'tankExpert7': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 238),
 'tankExpert8': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 239),
 'tankExpert9': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 240),
 'tankExpert10': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 241),
 'tankExpert11': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 242),
 'tankExpert12': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 243),
 'tankExpert13': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 244),
 'tankExpert14': _makeAchieve(_AT.CUSTOM, _AS.SPECIAL, 245),
 'medalCrucialContribution': _makeAchieve(_AT.REPEATABLE, _AS.GROUP, 51),
 'medalBrothersInArms': _makeAchieve(_AT.REPEATABLE, _AS.GROUP, 52),
 'armoredFist': _makeAchieve(_AT.REPEATABLE, _AS.GROUP, 53),
 'tacticalBreakthrough': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 10, 'maxTacticalBreakthroughSeries', 'tacticalBreakthroughSeries'),
 'diehard': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 11, 'maxDiehardSeries', 'diehardSeries'),
 'invincible': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 67, 'maxInvincibleSeries', 'invincibleSeries'),
 'handOfDeath': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 202, 'maxKillingSeries', 'killingSeries'),
 'armorPiercer': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 212, 'maxPiercingSeries', 'piercingSeries'),
 'titleSniper': _makeAchieve(_AT.SERIES, _AS.SPECIAL, 213, 'maxSniperSeries', 'sniperSeries'),
 'sniper': _makeAchieve(_AT.REPEATABLE, _AS.ACTION, 17),
 'rareAchievements': _makeAchieve(_AT.REPEATABLE, _AS.ACTION),
 'whiteTiger': _makeAchieve(_AT.REPEATABLE, _AS.ACTION),
 'medalWittmann': _makeAchieve(_AT.REPEATABLE, _AS.ACTION, 75)}
ACHIEVEMENT_SECTIONS_ORDER = (_AS.BATTLE,
 _AS.SPECIAL,
 _AS.EPIC,
 _AS.GROUP,
 _AS.MEMORIAL,
 _AS.CLASS,
 _AS.ACTION)
ACHIEVEMENT_SECTIONS_INDICES = dict(((n, i) for i, n in enumerate(ACHIEVEMENT_SECTIONS_ORDER)))