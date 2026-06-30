# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/AppEntry.py
# Compiled at: 2014-01-22 05:58:21
import WebBrowser
import constants
import BigWorld
from gui.Scaleform.managers.PopoverManager import PopoverManager
from gui.shared import events
from gui.Scaleform.daapi.business_layer import BusinessHandler
from gui.Scaleform.daapi.settings import VIEW_ALIAS
from gui.Scaleform.framework import ViewTypes
from gui.Scaleform.framework.application import App
from gui.Scaleform.managers.GlobalVarsManager import GlobalVarsManager
from gui.Scaleform.managers.SoundManager import SoundManager
from gui.Scaleform.managers.ColorSchemeManager import ColorSchemeManager
from gui.Scaleform.managers.ContextMenuManager import ContextMenuManager
from gui.Scaleform.managers.GuiItemsManager import GuiItemsManager
from gui.Scaleform.managers.VoiceChatManager import VoiceChatManager
from gui.Scaleform.managers.UtilsManager import UtilsManager
from gui.Scaleform.managers.GameInputMgr import GameInputMgr
from gui.Scaleform.framework.managers.containers import POP_UP_CRITERIA
from gui.shared import EVENT_BUS_SCOPE

class AppEntry(App):

    def __init__(self):
        businessHandler = BusinessHandler()
        businessHandler.create()
        super(AppEntry, self).__init__(businessHandler)
        self.browser = None
        return

    def _createManagers(self):
        super(AppEntry, self)._createManagers()
        self._varsMgr = GlobalVarsManager()
        self._soundMgr = SoundManager()
        self._colorSchemeMgr = ColorSchemeManager()
        self._contextMgr = ContextMenuManager()
        self._popoverManager = PopoverManager()
        self._guiItemsMgr = GuiItemsManager()
        self._voiceChatMgr = VoiceChatManager()
        self._utilsMgr = UtilsManager()
        self._gameInputMgr = GameInputMgr()

    def _loadCursor(self):
        self._containerMgr.load(VIEW_ALIAS.CURSOR)

    def _loadWaiting(self):
        self._containerMgr.load(VIEW_ALIAS.WAITING)

    def hideViewInReplay(self):
        container = self.containerManager.getContainer(ViewTypes.VIEW)
        currentView = container.getView()
        if currentView:
            currentView.destroy()
        self.active(False)

    def afterCreate(self):
        super(AppEntry, self).afterCreate()
        if constants.IS_CHINA:
            self.browser = WebBrowser.ChinaWebBrowser(self, 'BrowserBg', (990, 550))
        self.fireEvent(events.GUICommonEvent(events.GUICommonEvent.APP_STARTED))
        self.addListener(events.GUICommonEvent.APP_LOGOFF, self.__logoffHandler, EVENT_BUS_SCOPE.GLOBAL)

    def beforeDelete(self):
        if self.browser is not None:
            self.browser.destroy()
        self.removeListener(events.GUICommonEvent.APP_LOGOFF, self.__logoffHandler, EVENT_BUS_SCOPE.GLOBAL)
        super(AppEntry, self).beforeDelete()
        return

    def logOffAfterFrameworkInit(self):
        self.fireEventAfterInitialization(events.GUICommonEvent(events.GUICommonEvent.APP_LOGOFF), EVENT_BUS_SCOPE.GLOBAL)

    def __logoffHandler(self, event):
        self.logoff(True)

    def logoff(self, disconnectNow=False):
        super(AppEntry, self).logoff(disconnectNow)
        if self.initialized:
            criteria = {POP_UP_CRITERIA.VIEW_ALIAS: VIEW_ALIAS.LOGIN}
            if not self.containerManager.isViewAvailable(ViewTypes.VIEW, criteria=criteria):
                self.fireEvent(events.ShowViewEvent(events.ShowViewEvent.SHOW_LOGIN))
        else:
            self.logOffAfterFrameworkInit()