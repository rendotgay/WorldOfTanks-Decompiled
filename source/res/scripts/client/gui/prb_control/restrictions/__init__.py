# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/prb_control/restrictions/__init__.py
# Compiled at: 2013-09-05 11:18:17
from prebattle_shared import decodeRoster

def createPermissions(functional, pID=None):
    clazz = functional._permClass
    rosterKey = functional.getRosterKey(pID=pID)
    if rosterKey is not None:
        team, _ = decodeRoster(rosterKey)
        rosterInfo = functional.getPlayerInfo(pID=pID, rosterKey=rosterKey)
        if rosterInfo is not None:
            return clazz(roles=functional.getRoles(pDatabaseID=rosterInfo.dbID), pState=rosterInfo.state, teamState=functional.getTeamState(team=team))
    return clazz()