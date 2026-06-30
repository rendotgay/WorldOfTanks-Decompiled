# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/helpers/time_utils.py
# Compiled at: 2014-01-21 05:42:59
import time
import BigWorld
import datetime
import calendar
from debug_utils import *

class _TimeCorrector(object):

    def __init__(self):
        self._evalTimeCorrection(time.time())

    def _evalTimeCorrection(self, serverUTCTime):
        self.__clientLoginTime = BigWorld.time()
        self.__serverLoginUTCTime = serverUTCTime

    def __loginDelta(self):
        return BigWorld.time() - self.__clientLoginTime

    timeCorrection = property(lambda self: self.serverUTCTime - time.time())
    serverUTCTime = property(lambda self: self.__serverLoginUTCTime + self.__loginDelta())

    @property
    def serverRegionalTime(self):
        regionalSecondsOffset = 0
        try:
            serverRegionalSettings = BigWorld.player().serverSettings['regional_settings']
            regionalSecondsOffset = serverRegionalSettings['starting_time_of_a_new_day']
        except Exception:
            LOG_CURRENT_EXCEPTION()

        return _g_instance.serverUTCTime + regionalSecondsOffset


_g_instance = _TimeCorrector()

def setTimeCorrection(serverUTCTime):
    _g_instance._evalTimeCorrection(serverUTCTime)


def makeLocalServerTime(serverTime):
    return serverTime - _g_instance.timeCorrection if serverTime else None


def makeLocalServerDatetime(serverDatetime):
    return serverDatetime - datetime.timedelta(seconds=_g_instance.timeCorrection) if isinstance(serverDatetime, datetime.datetime) else None


def utcToLocalDatetime(utcDatetime):
    return datetime.datetime.fromtimestamp(calendar.timegm(utcDatetime.timetuple()))


def getServerRegionalTime():
    return _g_instance.serverRegionalTime


def getServerRegionalTimeCurrentDay():
    ts = time.gmtime(_g_instance.serverRegionalTime)
    return ts.tm_hour * 3600 + ts.tm_min * 60 + ts.tm_sec


def getServerRegionalWeekDay():
    return datetime.datetime.utcfromtimestamp(_g_instance.serverRegionalTime).isoweekday()