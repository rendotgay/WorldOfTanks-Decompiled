# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/cyberSport/__init__.py
# Compiled at: 2013-10-24 08:25:26
__all___ = ('CyberSportIntroView', 'CyberSportMainWindow', 'CyberSportUnitsListView', 'CyberSportUnitView')

class PLAYER_GUI_STATUS(object):
    NORMAL = 0
    READY = 2
    BATTLE = 3
    LOCKED = 4
    CREATOR = 5


class SLOT_LABEL(object):
    DEFAULT = ''
    LOCKED = 'freezed'
    CLOSED = 'locked'
    NOT_AVAILABLE = 'notAvailable'
    EMPTY = 'emptySlot'


class NavigationStack(object):
    __stack = []

    @classmethod
    def clear(cls):
        cls.__stack = []

    @classmethod
    def exclude(cls, flashAlias):
        for item in cls.__stack[:]:
            if item[0] == flashAlias:
                cls.__stack.remove(item)

    @classmethod
    def hasHistory(cls):
        return len(cls.__stack)

    @classmethod
    def current(cls):
        return cls.__stack[-1] if len(cls.__stack) else None

    @classmethod
    def prev(cls):
        return cls.__stack[-2] if len(cls.__stack) > 1 else None

    @classmethod
    def nav2Next(cls, flashAlias, pyAlias, itemID):
        item = (flashAlias, pyAlias, itemID)
        if item not in cls.__stack:
            cls.__stack.append(item)

    @classmethod
    def nav2Prev(cls):
        return cls.__stack.pop() if len(cls.__stack) else None