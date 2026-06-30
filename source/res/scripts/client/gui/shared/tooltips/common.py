# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/tooltips/common.py
# Compiled at: 2014-01-21 05:42:59
import BigWorld
import constants
import gui
from gui import game_control
from helpers.i18n import makeString
from gui.shared.tooltips import ToolTipBaseData, TOOLTIP_TYPE
from gui.shared import g_eventsCache

class IgrTooltipData(ToolTipBaseData):

    def __init__(self, context):
        super(IgrTooltipData, self).__init__(context, TOOLTIP_TYPE.IGR)

    def getDisplayableData(self, *args):
        qLabels = []
        qProgress = []
        if game_control.g_instance.igr.getRoomType() == constants.IGR_TYPE.PREMIUM:
            quests = g_eventsCache.getQuests()
            for q in quests.itervalues():
                if q.accountReqs.hasIGRCondition():
                    meta = q.getBonuses(True).get('meta')
                    if meta is not None:
                        qLabels.append(meta.format())
                    else:
                        isWin = q._data['conditions']['postBattle'].get('win', False)
                        battlesCount = q._data['conditions']['bonus'].get('battles')
                        if battlesCount is not None:
                            curProgress = 0
                            if q._progress is not None:
                                curProgress = q._progress.values()[0].get('battlesCount', 0)
                            else:
                                qProgress.append([curProgress, battlesCount.get('value', 0), makeString('#quests:igr/tooltip/winsLabel') if isWin else makeString('#quests:igr/tooltip/battlesLabel')])

        template = gui.g_htmlTemplates['html_templates:lobby/tooltips']['igr_quest']
        descriptionTemplate = 'igr_description' if len(qLabels) == 0 else 'igr_description_with_quests'
        igrPercent = (game_control.g_instance.igr.getXPFactor() - 1) * 100
        return {'title': gui.makeHtmlString('html_templates:lobby/tooltips', 'igr_title', {}),
         'description': gui.makeHtmlString('html_templates:lobby/tooltips', descriptionTemplate, {'igrValue': '{0}%'.format(BigWorld.wg_getIntegralFormat(igrPercent))}),
         'quests': map(lambda i: i.format(**template.ctx), qLabels),
         'progressHeader': gui.makeHtmlString('html_templates:lobby/tooltips', 'igr_progress_header', {}),
         'progress': qProgress}


class EfficiencyTooltipData(ToolTipBaseData):

    def __init__(self, context):
        super(EfficiencyTooltipData, self).__init__(context, TOOLTIP_TYPE.EFFICIENCY)

    def getDisplayableData(self, _, value):
        return value