# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/PlayersPanel.py
# Compiled at: 2014-01-23 08:38:40
__author__ = 'd_trofimov'
from debug_utils import LOG_ERROR
from windows import UIInterface
from weakref import proxy
from external_strings_utils import normalized_unicode_trim, unicode_from_utf8

class PlayersPanel(UIInterface):

    def __init__(self, parentUI, isLeft, isColorBlind=False):
        super(PlayersPanel, self).__init__()
        self.proxy = proxy(self)
        self.GUICtrl = None
        self.__parentUI = parentUI
        self.__isLeft = isLeft
        self.defineColorFlags(isColorBlind=isColorBlind)
        return

    def populateUI(self, proxy):
        super(PlayersPanel, self).populateUI(proxy)
        if self.__isLeft:
            self.GUICtrl = self.uiHolder.getMember('_level0.leftPanel')
        else:
            self.GUICtrl = self.uiHolder.getMember('_level0.rightPanel')
        self.GUICtrl.script = self

    def setTeamValuesData(self, data):
        self.GUICtrl.setTeamValues(data)

    def defineColorFlags(self, isColorBlind=False):
        self.__colorGroup = 'color_blind' if isColorBlind else 'default'

    def getNameStr(self, item, isSelected, labelMaxLength):
        unicodeStr, _ = unicode_from_utf8(item['label'])
        if len(unicodeStr) > labelMaxLength:
            tmpStr = '{0}..'.format(normalized_unicode_trim(item['label'], labelMaxLength - 2))
        else:
            tmpStr = item['label']
        return self.__wrapTextsByHtml(item, isSelected, tmpStr)

    def getFragsStr(self, item, isSelected):
        tmpStr = str(item['frags'])
        if tmpStr == '0':
            tmpStr = ' '
        return self.__wrapTextsByHtml(item, isSelected, tmpStr)

    def getVehiclesStr(self, item, isSelected):
        tmpStr = item['vehicle']
        return self.__wrapTextsByHtml(item, isSelected, tmpStr)

    def __wrapTextsByHtml(self, item, isSelected, text):
        vehicleState = item['vehicleState']
        IS_AVATAR_READY = 2
        IS_ALIVE = 1
        isIntoArena = vehicleState & IS_AVATAR_READY != 0
        isAlive = vehicleState & IS_ALIVE != 0
        if isSelected:
            return self.__getHTMLText('selected' if isIntoArena else 'selected_dead', text)
        isAliveAndIntoArena = isAlive and isIntoArena
        if item['VIP']:
            return self.__getHTMLText('VIP' if isAliveAndIntoArena else 'VIP_dead', text)
        elif item['squad'] > 10:
            return self.__getHTMLText('squad' if isAliveAndIntoArena else 'squad_dead', text)
        elif item['teamKiller']:
            return self.__getHTMLText('teamkiller' if isAliveAndIntoArena else 'teamkiller_dead', text)
        else:
            return self.__getHTMLText('normal' if isAliveAndIntoArena else 'normal_dead', text)

    def getPlayerNameLength(self):
        return self.GUICtrl.getPlayerNameLength()

    def __getHTMLText(self, colorScheme, text):
        csManager = self.__parentUI.colorManager
        scheme = csManager.getScheme(colorScheme)
        makeRGB = csManager._makeRGB
        if self.__colorGroup in scheme:
            color = makeRGB(scheme[self.__colorGroup])
        elif csManager.DEFAULT_TAG in scheme:
            color = makeRGB(scheme[csManager.DEFAULT_TAG])
        else:
            LOG_ERROR('Current color scheme not found', scheme, self.__colorGroup)
            color = 0
        if color:
            result = "<font color='#%06x'>%s</font><br/>" % (color, text)
        else:
            result = '<font>%s</font><br/>' % text
        return result