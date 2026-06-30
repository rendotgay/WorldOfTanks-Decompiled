# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/messenger/proto/interfaces.py
# Compiled at: 2013-07-28 12:08:50


class IProtoPlugin(object):

    def connect(self, scope):
        pass

    def disconnect(self):
        pass

    def clear(self):
        pass


class IEntityFindCriteria(object):

    def filter(self, entity):
        return False


class ISearchHandler(object):

    def onSearchComplete(self, result):
        pass

    def onSearchFailed(self, reason):
        pass


class ISearchProcessor(object):

    def addHandler(self, handler):
        pass

    def removeHandler(self, handler):
        pass

    def find(self, token, **kwargs):
        pass

    def getSearchResultLimit(self):
        pass


class IServerError(object):

    def getTitle(self):
        pass

    def getMessage(self):
        pass

    def isModal(self):
        return False


class IIncomingMessageFilter(object):

    def filter(self, message):
        pass


class IOutgoingMessageFilter(object):

    def filter(self, message):
        pass