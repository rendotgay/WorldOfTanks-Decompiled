# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/profile/ProfileUtils.py
# Compiled at: 2013-11-22 01:11:30
import pickle
from debug_utils import LOG_DEBUG
from dossiers2.custom.config import RECORD_CONFIGS
from dossiers2.ui.achievements import ACHIEVEMENT_SECTION, ACHIEVEMENT_TYPE
from gui.shared import g_itemsCache
from gui.shared.gui_items.dossier.achievements import RareAchievement

class ProfileUtils(object):
    UNAVAILABLE_VALUE = -1

    def __init__(self):
        super(ProfileUtils, self).__init__()

    @staticmethod
    def packProfileDossierInfo(targetData):
        outcome = ProfileUtils.packProfileCommonInfo(targetData)
        vehicle = g_itemsCache.items.getItemByCD(targetData.getMaxXpVehicle())
        outcome['maxXPByVehicle'] = vehicle.shortUserName if vehicle is not None else ''
        outcome['marksOfMastery'] = targetData.getMarksOfMastery()[3]
        outcome['totalUserVehiclesCount'] = len(targetData.getVehicles())
        return outcome

    @staticmethod
    def packProfileCommonInfo(targetData):
        outcome = {}
        outcome['battlesCount'] = targetData.getBattlesCount()
        outcome['lossesCount'] = targetData.getLosses()
        outcome['winsCount'] = targetData.getWinsCount()
        outcome['hitsEfficiency'] = targetData.getHitsEfficiency()
        outcome['maxXP'] = targetData.getMaxXp()
        outcome['avgXP'] = targetData.getAvgXP()
        return outcome

    @staticmethod
    def packAchievementList(target, dossier, isDossierForCurrentUser):
        return [ ProfileUtils.packAchievement(a, dossier, isDossierForCurrentUser) for a in target ]

    @staticmethod
    def packAchievement(achievement, dossier, isDossierForCurrentUser):
        dcd = pickle.dumps(dossier.dossier.makeCompDescr())
        isRare = isinstance(achievement, RareAchievement)
        rareID = None
        name = achievement.name
        if isRare:
            rareID = achievement.requestImageID()
            name = 'rare%d' % achievement.rareID
        type = achievement.getType()
        section = achievement.getSection()
        minRecordValue = -1
        if type == ACHIEVEMENT_TYPE.SERIES and section == ACHIEVEMENT_SECTION.SPECIAL:
            minRecordValue = RECORD_CONFIGS.get(name)
        return {'name': name,
         'value': achievement.value,
         'section': section,
         'type': type,
         'dossierCompDescr': dcd,
         'rareIconId': rareID,
         'isRare': isRare,
         'isDone': achievement.isDone,
         'lvlUpTotalValue': achievement.lvlUpTotalValue,
         'lvlUpValue': achievement.lvlUpValue,
         'isDossierForCurrentUser': isDossierForCurrentUser,
         'description': achievement.description,
         'userName': achievement.userName,
         'icon': achievement.icon,
         'dossierType': dossier.dossierType,
         'isInDossier': achievement.isInDossier(name, dossier),
         'minValueForRecord': minRecordValue}