# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/managers/UtilsManager.py
# Compiled at: 2013-12-10 05:11:53
from helpers import i18n
import nations
import BigWorld
from gui import GUI_NATIONS
from gui.Scaleform.framework.entities.abstract.UtilsManagerMeta import UtilsManagerMeta

class UtilsManager(UtilsManagerMeta):

    def getGUINations(self):
        return GUI_NATIONS

    def getNationNames(self):
        return nations.NAMES

    def getNationIndices(self):
        return nations.INDICES

    def changeStringCasing(self, string, isUpper, properties):
        case_string = str(string).decode('utf-8')
        lang_code = i18n.makeString('#settings:LANGUAGE_CODE')
        if lang_code == 'tr':
            case_string = BigWorld.wg_changeStringCasing(string, 31, 1, 0, isUpper)
        elif lang_code == 'el' and isUpper:
            case_string = case_string.upper()
            wrong = i18n.makeString('#settings:WRONG_UPPER').decode('utf-8')
            right = i18n.makeString('#settings:RIGHT_UPPER').decode('utf-8')
            for i, s in enumerate(wrong):
                case_string = case_string.replace(s, right[i])

        elif isUpper:
            case_string = case_string.upper()
        else:
            case_string = case_string.lower()
        return case_string