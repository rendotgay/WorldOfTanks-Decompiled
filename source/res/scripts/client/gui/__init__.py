# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/__init__.py
# Compiled at: 2014-01-21 05:42:59
import ResMgr, nations
from collections import defaultdict
from constants import IS_DEVELOPMENT
from gui.GuiSettings import GuiSettings
from debug_utils import LOG_ERROR, LOG_CURRENT_EXCEPTION
from helpers.html.templates import XMLCollection
g_guiResetters = set()
g_repeatKeyHandlers = set()
g_keyEventHandlers = set()
g_mouseEventHandlers = set()
g_tankActiveCamouflage = {}
GUI_SETTINGS = GuiSettings()
DEPTH_OF_Disconnect = 0.0
DEPTH_OF_Postmortem = 0.01
DEPTH_OF_BotsMenu = 0.05
DEPTH_OF_Battle = 0.1
DEPTH_OF_Statistic = 0.1
DEPTH_OF_PlayerBonusesPanel = 0.2
DEPTH_OF_Minimap = 0.5
DEPTH_OF_Aim = 0.6
DEPTH_OF_Binoculars = 0.55
DEPTH_OF_GunMarker = 0.56
DEPTH_OF_VehicleMarker = 0.9
CLIENT_ENCODING = '1251'
VERSION_FILE_PATH = '../version.xml'
TANKMEN_ROLES_ORDER_DICT = {'plain': ('commander', 'gunner', 'driver', 'radioman', 'loader'),
 'enum': ('commander', 'gunner1', 'gunner2', 'driver', 'radioman1', 'radioman2', 'loader1', 'loader2')}

def onRepeatKeyEvent(event):
    safeCopy = frozenset(g_repeatKeyHandlers)
    processed = False
    for handler in safeCopy:
        try:
            processed = handler(event)
            if processed:
                break
        except Exception:
            LOG_CURRENT_EXCEPTION()

    safeCopy = None
    return processed


NONE_NATION_NAME = 'none'
ALL_NATION_INDEX = -1
GUI_NATIONS = tuple((n for i, n in enumerate(nations.AVAILABLE_NAMES)))
try:
    new_order_list = [ x for x in GUI_SETTINGS.nations_order if x in nations.AVAILABLE_NAMES ]
    for i, n in enumerate(nations.AVAILABLE_NAMES):
        if n not in new_order_list:
            new_order_list.append(n)

    GUI_NATIONS = tuple(new_order_list)
except AttributeError:
    LOG_ERROR('Could not read nations order from XML. Default order.')

GUI_NATIONS_ORDER_INDEX = dict(((n, i) for i, n in enumerate(GUI_NATIONS)))
GUI_NATIONS_ORDER_INDEX[NONE_NATION_NAME] = nations.NONE_INDEX

def nationCompareByName(first, second):
    if second is None:
        return -1
    else:
        return 1 if first is None else GUI_NATIONS_ORDER_INDEX[first] - GUI_NATIONS_ORDER_INDEX[second]


def nationCompareByIndex(first, second):

    def getNationName(idx):
        return nations.NAMES[idx] if idx != nations.NONE_INDEX else NONE_NATION_NAME

    return nationCompareByName(getNationName(first), getNationName(second))


def getNationIndex(nationOrderIndex):
    return nations.INDICES.get(GUI_NATIONS[nationOrderIndex]) if nationOrderIndex < len(GUI_NATIONS) else None


HTML_TEMPLATES_DIR_PATH = 'gui/{0:>s}.xml'
HTML_TEMPLATES_PATH_DELIMITER = ':'

class HtmlTemplatesCache(defaultdict):

    def __missing__(self, key):
        path = key.split(HTML_TEMPLATES_PATH_DELIMITER, 1)
        domain = HTML_TEMPLATES_DIR_PATH.format(path[0])
        ns = path[1] if len(path) > 1 else ''
        value = XMLCollection(domain, ns)
        value.load()
        self[key] = value
        return value


g_htmlTemplates = HtmlTemplatesCache()
if IS_DEVELOPMENT:

    def _reload_ht():
        for collection in g_htmlTemplates.itervalues():
            collection.load(clear=True)


def makeHtmlString(path, key, ctx=None, **kwargs):
    return g_htmlTemplates[path].format(key, ctx=ctx, **kwargs)


if IS_DEVELOPMENT:
    from debug_utils import LOG_DEBUG

    def buyVehicle(typeName):
        import BigWorld
        from items import vehicles
        nation, id = vehicles.VehicleDescr(typeName=typeName).type.id
        BigWorld.player().shop.buyVehicle(nation, id, True, True, 0, lambda *args: LOG_DEBUG(args))


    def showBattleResults():
        TEST_DATA = {'personal': {'spotted': 3,
                      'repair': 0,
                      'xpPenalty': 0,
                      'creditsPenalty': 0,
                      'vehTypeLockTime': 0,
                      'damageAssistedTrack': 0,
                      'killerID': 0,
                      'damageReceived': 0,
                      'creditsToDraw': 0,
                      'heHitsReceived': 0,
                      'sniperDamageDealt': 0,
                      'piercedReceived': 0,
                      'premiumCreditsFactor10': 15,
                      'damageAssistedRadio': 0,
                      'shotsReceived': 0,
                      'premiumXPFactor10': 15,
                      'serviceProviderID': 0,
                      'xp': 492,
                      'droppedCapturePoints': 0,
                      'creditsContributionIn': 0,
                      'eventFreeXP': 0,
                      'damaged': 3,
                      'autoRepairCost': 0,
                      'typeCompDescr': 14609,
                      'achievementXP': 0,
                      'deathReason': -1,
                      'capturePoints': 0,
                      'aogasFactor10': 10,
                      'eventCredits': 202,
                      'health': 1950,
                      'details': {3844: {'spotted': 1,
                                         'hits': 2,
                                         'damageAssistedTrack': 0,
                                         'fire': 0,
                                         'deathReason': 0,
                                         'damageDealt': 590,
                                         'crits': 2,
                                         'pierced': 2,
                                         'damageAssistedRadio': 0,
                                         'he_hits': 0},
                                  3845: {'spotted': 1,
                                         'hits': 2,
                                         'damageAssistedTrack': 0,
                                         'fire': 0,
                                         'deathReason': 0,
                                         'damageDealt': 400,
                                         'crits': 65536,
                                         'pierced': 2,
                                         'damageAssistedRadio': 0,
                                         'he_hits': 0},
                                  3846: {'spotted': 1,
                                         'hits': 1,
                                         'damageAssistedTrack': 0,
                                         'fire': 0,
                                         'deathReason': 0,
                                         'damageDealt': 155,
                                         'crits': 0,
                                         'pierced': 1,
                                         'damageAssistedRadio': 0,
                                         'he_hits': 0}},
                      'isPrematureLeave': False,
                      'achievementCredits': 0,
                      'achievements': [148, 228],
                      'originalFreeXP': 24,
                      'isPremium': False,
                      'mileage': 236,
                      'freeXP': 24,
                      'noDamageShotsReceived': 0,
                      'kills': 3,
                      'eventTMenXP': 0,
                      'tkills': 0,
                      'team': 1,
                      'tmenXP': 492,
                      'pierced': 5,
                      'credits': 18764,
                      'eventGold': 200,
                      'igrXPFactor10': 10,
                      'accountDBID': 64,
                      'autoEquipCost': (0, 0),
                      'gold': 200,
                      'tdamageDealt': 0,
                      'markOfMastery': 0,
                      'isTeamKiller': False,
                      'hits': 5,
                      'dossierPopUps': [(228, 9), (148, 12)],
                      'eventXP': 0,
                      'he_hits': 0,
                      'potentialDamageReceived': 0,
                      'damageDealt': 1145,
                      'autoLoadCost': (6000, 0),
                      'originalCredits': 18562,
                      'dailyXPFactor10': 10,
                      'shots': 5,
                      'thits': 0,
                      'originalXP': 492,
                      'lifeTime': 40,
                      'questsProgress': {'Test_Buy7': (None, {'bonusCount': 0,
                                                        'xp': 5556,
                                                        'damageDealt': 6541,
                                                        'kills': 25}, {'bonusCount': 0,
                                                        'xp': 6048,
                                                        'damageDealt': 7686,
                                                        'kills': 28}),
                                         'Test_Buy31': (None, {'bonusCount': 7,
                                                         'battlesCount': 0}, {'bonusCount': 7,
                                                         'battlesCount': 1}),
                                         'Test_Buy22': (None, {'bonusCount': 8}, {'bonusCount': 9}),
                                         'Test_Buy9': (14609, {'unit_damageReceived': 0,
                                                        'bonusCount': 0,
                                                        'damageDealt': 1510,
                                                        'unit_spotted': 0,
                                                        'battlesCount': 4,
                                                        'xp': 1102,
                                                        'vehicleKills': 0}, {'unit_damageReceived': 0,
                                                        'unit_spotted': 0,
                                                        'damageDealt': 2655,
                                                        'bonusCount': 0,
                                                        'battlesCount': 5,
                                                        'xp': 1594,
                                                        'vehicleKills': 0}),
                                         'Test_Buy10': ('mediumTank', {'unit_damageReceived': 0,
                                                         'bonusCount': 0,
                                                         'damageDealt': 1510,
                                                         'unit_spotted': 0,
                                                         'battlesCount': 4,
                                                         'xp': 1102,
                                                         'vehicleKills': 0}, {'unit_damageReceived': 0,
                                                         'unit_spotted': 0,
                                                         'damageDealt': 2655,
                                                         'bonusCount': 0,
                                                         'battlesCount': 5,
                                                         'xp': 1594,
                                                         'vehicleKills': 0}),
                                         'Test_Buy11': ('level 10', {'unit_damageReceived': 0,
                                                         'unit_spotted': 0,
                                                         'damageDealt': 1510,
                                                         'bonusCount': 0,
                                                         'battlesCount': 3,
                                                         'xp': 1102,
                                                         'vehicleKills': 0}, {'unit_damageReceived': 0,
                                                         'bonusCount': 0,
                                                         'damageDealt': 2655,
                                                         'unit_spotted': 0,
                                                         'battlesCount': 4,
                                                         'xp': 1594,
                                                         'vehicleKills': 0}),
                                         'Test_Buy12': ('germany', {'unit_damageReceived': 0,
                                                         'bonusCount': 0,
                                                         'damageDealt': 1510,
                                                         'unit_spotted': 0,
                                                         'battlesCount': 4,
                                                         'xp': 1102,
                                                         'vehicleKills': 0}, {'unit_damageReceived': 0,
                                                         'unit_spotted': 0,
                                                         'damageDealt': 2655,
                                                         'bonusCount': 0,
                                                         'battlesCount': 5,
                                                         'xp': 1594,
                                                         'vehicleKills': 0}),
                                         'Test_Buy3': (None, {'bonusCount': 16}, {'bonusCount': 17})},
                      'creditsContributionOut': 0,
                      'achievementFreeXP': 0},
         'players': {64: {'name': 'zeo3',
                          'prebattleID': 3830,
                          'igrType': 0,
                          'clanAbbrev': '',
                          'team': 1,
                          'clanDBID': 0}},
         'vehicles': {3837: {'spotted': 3,
                             'damageAssistedTrack': 0,
                             'killerID': 0,
                             'damageReceived': 0,
                             'heHitsReceived': 0,
                             'sniperDamageDealt': 0,
                             'piercedReceived': 0,
                             'damageAssistedRadio': 0,
                             'shotsReceived': 0,
                             'xp': 492,
                             'droppedCapturePoints': 0,
                             'damaged': 3,
                             'typeCompDescr': 14609,
                             'achievementXP': 0,
                             'deathReason': -1,
                             'capturePoints': 0,
                             'health': 1950,
                             'isPrematureLeave': False,
                             'achievementCredits': 0,
                             'achievements': [148, 228],
                             'mileage': 236,
                             'noDamageShotsReceived': 0,
                             'kills': 3,
                             'tkills': 0,
                             'team': 1,
                             'pierced': 5,
                             'credits': 18562,
                             'accountDBID': 64,
                             'gold': 0,
                             'tdamageDealt': 0,
                             'isTeamKiller': False,
                             'hits': 5,
                             'he_hits': 0,
                             'potentialDamageReceived': 0,
                             'damageDealt': 1145,
                             'shots': 5,
                             'thits': 0,
                             'lifeTime': 40,
                             'achievementFreeXP': 0}},
         'common': {'finishReason': 1,
                    'guiType': 2,
                    'arenaCreateTime': 1389187665,
                    'duration': 40.699999999953434,
                    'arenaTypeID': 1025,
                    'winnerTeam': 1,
                    'vehLockMode': 0,
                    'bonusType': 1},
         'arenaUniqueID': 10725922525777L}
        from gui.shared import events
        from gui.shared import g_eventBus
        g_eventBus.handleEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_BATTLE_RESULTS, {'testData': TEST_DATA}))
        return None


    def startBattle():
        import BigWorld
        from CurrentVehicle import g_currentVehicle
        from account_helpers import gameplay_ctx

        def response(code):
            LOG_DEBUG('Developers room creation result', code)
            if code >= 0:
                for team in (1, 2):
                    BigWorld.player().prb_teamReady(team, True, gameplay_ctx.getDefaultMask(), lambda code: None)

        BigWorld.player().prb_createDev(1024, 60, BigWorld.player().name)
        BigWorld.player().prb_ready(g_currentVehicle.invID, response)