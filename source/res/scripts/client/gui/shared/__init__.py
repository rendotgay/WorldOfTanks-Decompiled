# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/__init__.py
# Compiled at: 2013-10-21 10:55:25
from gui.shared.ItemsCache import g_itemsCache, REQ_CRITERIA
from gui.shared.server_events.EventsCache import g_eventsCache
from gui.shared.event_bus import EventBus, EVENT_BUS_SCOPE
__all__ = ['g_eventBus',
 'g_loader',
 'getBattleUI',
 'getLobbyUI',
 'g_itemsCache',
 'g_eventsCache',
 'init',
 'start',
 'fini',
 'EVENT_BUS_SCOPE',
 'REQ_CRITERIA']
g_eventBus = EventBus()
g_loader = None

def getBattleUI():
    pass


def getLobbyUI():
    pass