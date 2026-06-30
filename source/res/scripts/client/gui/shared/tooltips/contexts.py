# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/tooltips/contexts.py
# Compiled at: 2014-01-22 05:38:26
import weakref
import gui
from CurrentVehicle import g_currentVehicle
from debug_utils import LOG_ERROR
from collections import namedtuple
from gui.shared import g_itemsCache
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.gui_items.Tankman import TankmanSkill
from gui.shared.gui_items.dossier import AccountDossier, VehicleDossier, TankmanDossier
from gui.shared.tooltips import TOOLTIP_COMPONENT, getDossier
from gui.shared.utils import findFirst, dossiers_utils
from gui.shared.utils.dossiers_utils import getAchievementType, getAchievementSection
from helpers.i18n import makeString

class StatsConfiguration(object):
    __slots__ = ('vehicle', 'sellPrice', 'buyPrice', 'unlockPrice', 'parentCD', 'node', 'xp', 'dailyXP')

    def __init__(self):
        self.vehicle = None
        self.sellPrice = False
        self.buyPrice = True
        self.unlockPrice = True
        self.parentCD = None
        self.node = None
        self.xp = True
        self.dailyXP = True
        return


class StatusConfiguration(object):
    __slots__ = ('vehicle', 'slotIdx', 'eqs', 'checkBuying', 'node', 'isResearchPage')

    def __init__(self):
        self.vehicle = None
        self.slotIdx = 0
        self.eqs = tuple()
        self.checkBuying = False
        self.node = None
        self.isResearchPage = False
        return


class ParamsConfiguration(object):
    __slots__ = ('vehicle', 'params', 'crew', 'eqs', 'devices', 'dossier', 'dossierType', 'isCurrentUserDossier')

    def __init__(self):
        self.vehicle = None
        self.params = True
        self.crew = True
        self.eqs = True
        self.devices = True
        self.dossier = None
        self.dossierType = None
        self.isCurrentUserDossier = True
        return


class ToolTipContext(object):

    def __init__(self, component, fieldsToExclude=None):
        self._component = component
        self._fieldsToExclude = fieldsToExclude or tuple()

    @property
    def fieldsToExclude(self):
        return self._fieldsToExclude

    def buildItem(self, *args):
        return None

    def getStatusConfiguration(self, item):
        return StatusConfiguration()

    def getStatsConfiguration(self, item):
        return StatsConfiguration()

    def getParamsConfiguration(self, item):
        return ParamsConfiguration()

    def getComponent(self):
        return self._component


class ShopContext(ToolTipContext):

    def __init__(self, fieldsToExclude=None):
        super(ShopContext, self).__init__(TOOLTIP_COMPONENT.SHOP, fieldsToExclude)

    def buildItem(self, intCD):
        return g_itemsCache.items.getItemByCD(int(intCD))

    def getStatusConfiguration(self, item):
        value = super(ShopContext, self).getStatusConfiguration(item)
        value.checkBuying = True
        return value

    def getStatsConfiguration(self, item):
        value = super(ShopContext, self).getStatsConfiguration(item)
        value.unlockPrice = not item.isUnlocked
        value.xp = False
        value.dailyXP = False
        return value

    def getParamsConfiguration(self, item):
        value = super(ShopContext, self).getParamsConfiguration(item)
        value.params = gui.GUI_SETTINGS.technicalInfo
        value.eqs = False
        value.devices = False
        return value


class InventoryContext(ToolTipContext):

    def __init__(self, fieldsToExclude=None):
        super(InventoryContext, self).__init__(TOOLTIP_COMPONENT.INVENTORY, fieldsToExclude)

    def buildItem(self, intCD):
        return g_itemsCache.items.getItemByCD(int(intCD))

    def getStatsConfiguration(self, item):
        value = super(InventoryContext, self).getStatsConfiguration(item)
        value.buyPrice = False
        value.unlockPrice = False
        value.sellPrice = True
        value.xp = getattr(item, 'xp', 0) > 0
        value.dailyXP = True
        return value

    def getParamsConfiguration(self, item):
        value = super(InventoryContext, self).getParamsConfiguration(item)
        value.params = gui.GUI_SETTINGS.technicalInfo
        return value


class CarouselContext(InventoryContext):

    def __init__(self, fieldsToExclude=None):
        super(InventoryContext, self).__init__(fieldsToExclude)
        self._component = TOOLTIP_COMPONENT.CAROUSEL

    def buildItem(self, invID):
        return g_itemsCache.items.getVehicle(int(invID))


class HangarContext(ToolTipContext):

    def __init__(self, fieldsToExclude=None):
        super(HangarContext, self).__init__(TOOLTIP_COMPONENT.HANGAR, fieldsToExclude)
        self._slotIdx = 0
        self._vehicle = None
        return

    def buildItem(self, intCD, slotIdx=0):
        self._slotIdx = int(slotIdx)
        self._vehicle = g_currentVehicle.item
        return g_itemsCache.items.getItemByCD(int(intCD))

    def getStatusConfiguration(self, item):
        value = super(HangarContext, self).getStatusConfiguration(item)
        value.checkBuying = not item.isInstalled(self._vehicle, self._slotIdx)
        value.vehicle = self._vehicle
        value.slotIdx = self._slotIdx
        return value

    def getStatsConfiguration(self, item):
        value = super(HangarContext, self).getStatsConfiguration(item)
        value.unlockPrice = not item.isUnlocked
        value.buyPrice = not item.isInstalled(self._vehicle, self._slotIdx)
        value.xp = True
        value.dailyXP = True
        value.vehicle = self._vehicle
        return value

    def getParamsConfiguration(self, item):
        value = super(HangarContext, self).getParamsConfiguration(item)
        value.params = gui.GUI_SETTINGS.technicalInfo
        value.vehicle = self._vehicle
        return value


class TankmanHangarContext(HangarContext):

    def buildItem(self, invID):
        return g_itemsCache.items.getTankman(int(invID))


class TechTreeContext(ShopContext):

    def __init__(self, fieldsToExclude=None):
        super(TechTreeContext, self).__init__(fieldsToExclude)
        self._vehicle = None
        self._node = None
        self._parentCD = None
        return

    def buildItem(self, node, parentCD):
        self._vehicle = g_itemsCache.items.getItemByCD(int(parentCD))
        self._node = node
        self._parentCD = parentCD
        return g_itemsCache.items.getItemByCD(int(node.id))

    def getStatusConfiguration(self, item):
        value = super(TechTreeContext, self).getStatusConfiguration(item)
        value.vehicle = self._vehicle
        value.node = self._node
        value.isResearchPage = True
        return value

    def getStatsConfiguration(self, item):
        value = super(TechTreeContext, self).getStatsConfiguration(item)
        value.vehicle = self._vehicle
        value.node = self._node
        value.parentCD = self._parentCD
        value.xp = getattr(item, 'xp', 0) > 0
        value.dailyXP = False
        return value

    def getParamsConfiguration(self, item):
        value = super(TechTreeContext, self).getParamsConfiguration(item)
        value.vehicle = self._vehicle
        return value


class TechMainContext(HangarContext):

    def __init__(self, fieldsToExclude=None):
        super(TechMainContext, self).__init__(fieldsToExclude)
        self._eqs = tuple()

    def buildItem(self, compact, slotIdx=0, eqs=None):
        if eqs is not None:
            self._eqs = eqs
        return super(TechMainContext, self).buildItem(compact, slotIdx=slotIdx)

    def getStatusConfiguration(self, item):
        value = super(TechMainContext, self).getStatusConfiguration(item)
        value.eqs = self._eqs
        value.checkBuying = True
        return value

    def getStatsConfiguration(self, item):
        value = super(TechMainContext, self).getStatsConfiguration(item)
        value.buyPrice = True
        return value


class PersonalCaseContext(ToolTipContext):
    SKILL_MOCK = namedtuple('SkillMock', ('userName', 'shortDescription', 'description', 'count', 'level'))

    def __init__(self, fieldsToExclude=None):
        super(PersonalCaseContext, self).__init__(TOOLTIP_COMPONENT.PERSONAL_CASE, fieldsToExclude)

    def buildItem(self, skillID, tankmanID):
        tankman = g_itemsCache.items.getTankman(int(tankmanID))
        skill = findFirst(lambda x: x.name == skillID, tankman.skills)
        if skill is None:
            skill = TankmanSkill(skillID)
        return skill


class NewSkillContext(PersonalCaseContext):

    def buildItem(self, tankmanID):
        tankman = g_itemsCache.items.getTankman(int(tankmanID))
        skillsCount, lastSkillLevel = (0, 0)
        if tankman is not None:
            skillsCount, lastSkillLevel = tankman.newSkillCount
        return self.SKILL_MOCK(makeString('#tooltips:personal_case/skills/new/header'), makeString('#tooltips:personal_case/skills/new/body'), makeString('#tooltips:personal_case/skills/new/body'), skillsCount, lastSkillLevel)


class ProfileContext(ToolTipContext):
    ACHIEVEMENT_MOCK = namedtuple('AchievemenMock', ('name', 'userName', 'bigIcon', 'getType', 'getSection', 'description', 'getValue', 'value', 'heroInfo', 'isActive', 'isInDossier', 'getConditions', 'vehiclesList', 'fullVehListLen'))

    def __init__(self, fieldsToExclude=None):
        super(ProfileContext, self).__init__(TOOLTIP_COMPONENT.PROFILE, fieldsToExclude)
        self._dossier = None
        self._dossierType = None
        self._isCurrentUserDossier = True
        return

    def buildItem(self, dossierType, dossierCompDescr, achieveName, isRare, isCurrentUserDossier):
        dossierDescr = getDossier(dossierType, dossierCompDescr)
        proxy = weakref.proxy(g_itemsCache.items) if isCurrentUserDossier else None
        if dossierType == GUI_ITEM_TYPE.ACCOUNT_DOSSIER:
            dossier = AccountDossier(dossierDescr, isCurrentUserDossier, proxy=proxy)
        elif dossierType == GUI_ITEM_TYPE.VEHICLE_DOSSIER:
            dossier = VehicleDossier(dossierDescr)
            self._component = TOOLTIP_COMPONENT.PROFILE_VEHICLE
        elif dossierType == GUI_ITEM_TYPE.TANKMAN_DOSSIER:
            dossier = TankmanDossier(None, dossierDescr, g_itemsCache.items.getAccountDossier())
        else:
            LOG_ERROR('Unsupported dossier type: ', dossierType)
            return
        self._dossier = dossier
        self._dossierType = dossierType
        self._isCurrentUserDossier = isCurrentUserDossier
        if isRare:
            achieveName, rareID = 'rareAchievements', int(achieveName.replace('rare', ''))
            return dossier.getAchievement(achieveName).get(rareID)
        else:
            return dossier.getAchievement(achieveName)
            return

    def getParamsConfiguration(self, item):
        value = super(ProfileContext, self).getParamsConfiguration(item)
        value.dossier = self._dossier
        value.dossierType = self._dossierType
        value.isCurrentUserDossier = self._isCurrentUserDossier
        return value


class BattleResultContext(ProfileContext):

    def __init__(self, fieldsToExclude=None):
        super(BattleResultContext, self).__init__(fieldsToExclude)
        self._component = TOOLTIP_COMPONENT.PROFILE

    def buildItem(self, name, rank=0):
        type = getAchievementType(name)
        value = 0
        iconFileName = name
        if type == 'class':
            value = rank
            iconFileName = '%s%d' % (iconFileName, rank)
        userName = makeString('#achievements:%s' % name)
        if type == 'class':
            if name == 'markOfMastery':
                userName %= {'name': makeString('#achievements:achievement/master%d' % rank)}
            else:
                rank = str(rank) if rank != 0 else ''
                userName %= makeString('#achievements:achievement/rank%s' % rank)
        icon = '../maps/icons/achievement/big/%s.png' % iconFileName
        return self.ACHIEVEMENT_MOCK(name, userName, icon, lambda *args: type, lambda *args: getAchievementSection(name), dossiers_utils.getMedalDescription(name, rank), lambda *args: value, value, dossiers_utils.getMedalHeroInfo(name), True, lambda *args: True, lambda *args: dossiers_utils.getMedalCondition(name), None, 0)


class FinalStatisticContext(ToolTipContext):

    def __init__(self, fieldsToExclude=None):
        super(FinalStatisticContext, self).__init__(TOOLTIP_COMPONENT.FINAL_STATISTIC, fieldsToExclude)


class CyberSportUnitContext(ToolTipContext):

    def __init__(self, fieldsToExclude=None):
        super(CyberSportUnitContext, self).__init__(TOOLTIP_COMPONENT.CYBER_SPORT_UNIT, fieldsToExclude)