# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/OfflineEntity.py
# Compiled at: 2013-03-04 07:42:18
import BigWorld

class OfflineEntity(BigWorld.Entity):

    def __init__(self):
        pass

    def prerequisites(self):
        return []

    def onEnterWorld(self, prereqs):
        pass

    def onLeaveWorld(self):
        pass


class PlayerOfflineEntity(BigWorld.Entity):

    def __init__(self):
        pass

    def prerequisites(self):
        return []

    def onEnterWorld(self, prereqs):
        pass

    def onLeaveWorld(self):
        pass

    def newFakeModel(self):
        return BigWorld.Model('objects/fake_model.model')

    def handleKeyEvent(self, event):
        return False