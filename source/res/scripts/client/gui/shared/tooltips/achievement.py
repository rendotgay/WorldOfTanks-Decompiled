# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/tooltips/achievement.py
# Compiled at: 2014-01-14 07:58:01
from dossiers2.custom.config import RECORD_CONFIGS
from dossiers2.ui.achievements import ACHIEVEMENTS
from gui.shared import g_itemsCache
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.tooltips import ToolTipParameterField, ToolTipDataField, ToolTipData, ToolTipAttrField, ToolTipMethodField, ToolTipAttrCheckField, ToolTipBaseData, TOOLTIP_TYPE
from gui.shared.utils import dossiers_utils
from gui.shared.utils.dossiers_utils import ACHIEVEMENTS_NEXT_LEVEL_VALUES
from helpers.i18n import makeString

class AchievementParamsField(ToolTipParameterField):

    def _getValue(self):
        achievement = self._tooltip.item
        configuration = self._tooltip.context.getParamsConfiguration(achievement)
        dossier = configuration.dossier
        isCurrentUserDossier = configuration.isCurrentUserDossier
        result = [[]]
        if dossier is None:
            return result
        else:
            type = achievement.getType()
            dossierDescr = dossier.getDossierDescr()
            pair = ACHIEVEMENTS_NEXT_LEVEL_VALUES.get(achievement.name, {})
            recordName = pair.get('name')
            recordFunc = pair.get('func')
            if recordName and recordFunc:
                recordValue = recordFunc(dossierDescr)
                if recordValue and recordValue > 0:
                    result[-1].append([recordName, recordValue])
            if type == 'series':
                recordName = ACHIEVEMENTS[achievement.name]['record']
                recordValue = None
                if recordName in dossierDescr['achievements']:
                    recordValue = dossierDescr['achievements'][recordName]
                elif recordName in dossierDescr['achievements7x7']:
                    recordValue = dossierDescr['achievements7x7'][recordName]
                result[-1].append([recordName, recordValue])
            vehiclesList = achievement.vehiclesList
            fullVehListLen = achievement.fullVehListLen
            listTitle = 'vehicles'
            if achievement.name in dossiers_utils.TANK_EXPERT_GROUP:
                listTitle = 'vehiclesToKill'
            elif achievement.name in dossiers_utils.MECH_ENGINEER_GROUP:
                listTitle = 'vehiclesToResearch'
            if vehiclesList is not None and (isCurrentUserDossier or achievement.name not in dossiers_utils.MECH_ENGINEER_GROUP):
                result[-1].append([listTitle, vehiclesList, fullVehListLen])
            return result


class AchievementStatsField(ToolTipDataField):

    def _getValue(self):
        result = dict()
        achievement = self._tooltip.item
        type = achievement.getType()
        if type == 'class':
            result['classParams'] = RECORD_CONFIGS.get(achievement.name)
        return result


class AchievementIsInDossierField(ToolTipDataField):

    def _getValue(self):
        achievement = self._tooltip.item
        configuration = self._tooltip.context.getParamsConfiguration(achievement)
        key = achievement.name
        if achievement.name == 'rareAchievements':
            key = achievement.rareID
        return achievement.isInDossier(key, configuration.dossier)


class AchievementRecordsField(ToolTipDataField):

    def _getValue(self):
        records = {'current': None,
         'nearest': None}
        achievement = self._tooltip.item
        configuration = self._tooltip.context.getParamsConfiguration(achievement)
        dossier = configuration.dossier
        dossierType = configuration.dossierType
        isCurrentUserDossier = configuration.isCurrentUserDossier
        if dossier is not None and dossierType == GUI_ITEM_TYPE.ACCOUNT_DOSSIER and isCurrentUserDossier:
            dossierDescr = dossier.getDossierDescr()
            if achievement.getType() == 'series' and dossierDescr['a15x15Cut']:
                wereInBattle = set(dossierDescr['a15x15Cut'].keys())
                vehicleRecords = set()
                for vehCD in wereInBattle:
                    vehicleDossier = g_itemsCache.items.getVehicleDossier(vehCD)
                    vehicleValue = dossiers_utils.getMedalValue(achievement.name, vehicleDossier.dossier)
                    if vehicleValue:
                        vehicle = g_itemsCache.items.getItemByCD(vehCD)
                        vehicleRecords.add((vehicle.userName, vehicleValue))
                        if vehicleValue == achievement.value:
                            records['current'] = vehicle.userName

                records['nearest'] = sorted(vehicleRecords, key=lambda x: x[1], reverse=True)[:3]
        return records


class AchievementTooltipData(ToolTipData):

    def __init__(self, context):
        super(AchievementTooltipData, self).__init__(context, TOOLTIP_TYPE.ACHIEVEMENT)
        self.fields = (ToolTipAttrField(self, 'name', 'userName'),
         ToolTipAttrField(self, 'icon', 'bigIcon'),
         ToolTipMethodField(self, 'type', 'getType'),
         ToolTipMethodField(self, 'section', 'getSection'),
         ToolTipAttrField(self, 'descr', 'description'),
         ToolTipMethodField(self, 'value', 'getValue'),
         ToolTipAttrField(self, 'historyDescr', 'heroInfo'),
         ToolTipAttrCheckField(self, 'inactive', False, 'isActive'),
         ToolTipMethodField(self, 'condition', 'getConditions'),
         AchievementParamsField(self, 'params'),
         AchievementStatsField(self, 'stats'),
         AchievementIsInDossierField(self, 'isInDossier'),
         AchievementRecordsField(self, 'records'))


class GlobalRatingTooltipData(ToolTipBaseData):

    def __init__(self, context):
        super(GlobalRatingTooltipData, self).__init__(context, TOOLTIP_TYPE.ACHIEVEMENT)

    def getDisplayableData(self, *args):
        return {'name': makeString('#achievements:globalRating'),
         'descr': dossiers_utils.getMedalDescription('globalRating'),
         'isInDossier': True}