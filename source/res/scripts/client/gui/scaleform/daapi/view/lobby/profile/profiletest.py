# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/profile/ProfileTest.py
# Compiled at: 2013-07-28 12:08:50
from gui.WindowsManager import g_windowsManager
from gui.shared import events, EVENT_BUS_SCOPE

class _ProfileTest(object):

    def __init__(self):
        pass

    def showProfileWindow(self, userName='Happy_3rd_friend'):
        g_windowsManager.window.fireEvent(events.ShowWindowEvent(events.ShowWindowEvent.SHOW_PROFILE_WINDOW, {'userName': userName}), EVENT_BUS_SCOPE.LOBBY)


g_instance = _ProfileTest()