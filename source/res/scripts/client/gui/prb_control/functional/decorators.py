# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/prb_control/functional/decorators.py
# Compiled at: 2013-08-21 02:57:32
from adisp import process
from gui.shared.utils.functions import checkAmmoLevel

def vehicleAmmoCheck(func):

    @process
    def wrapper(*args, **kwargs):
        res = yield checkAmmoLevel()
        if res:
            func(*args, **kwargs)

    return wrapper