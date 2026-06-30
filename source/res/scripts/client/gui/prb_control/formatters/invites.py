# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/prb_control/formatters/invites.py
# Compiled at: 2013-10-28 12:10:12
import BigWorld
from constants import PREBATTLE_TYPE, PREBATTLE_INVITE_STATE
from gui import makeHtmlString
from gui.LobbyContext import g_lobbyContext
from gui.prb_control.formatters import getPrebattleFullDescription
from gui.prb_control.formatters import getBattleSessionStartTimeString
from gui.prb_control.prb_helpers import prbInvitesProperty
from gui.prb_control.prb_helpers import prbDispatcherProperty
from gui.prb_control.prb_helpers import prbAutoInvitesProperty
from helpers import i18n
import types
INVITES_I18N_FILE = 'invites'
DEFAULT_INVITE_I18N_TEXT_KEY = '#' + INVITES_I18N_FILE + ':invites/%s/invite'
PRB_INVITE_TEXT_I18N_KEYS = {PREBATTLE_INVITE_STATE.ACTIVE: DEFAULT_INVITE_I18N_TEXT_KEY,
 PREBATTLE_INVITE_STATE.ACCEPTED: '#' + INVITES_I18N_FILE + ':invites/%s/accept',
 PREBATTLE_INVITE_STATE.DECLINED: '#' + INVITES_I18N_FILE + ':invites/%s/reject',
 PREBATTLE_INVITE_STATE.EXPIRED: ('#' + INVITES_I18N_FILE + ':invites/%s/invalidInvite/sender-side', '#' + INVITES_I18N_FILE + ':invites/%s/invalidInvite/receiver-side')}
PRB_INVITE_NOTE_I18N_KEYS = {'change': '#' + INVITES_I18N_FILE + ':invites/note/server_change',
 'leave': '#' + INVITES_I18N_FILE + ':invites/note/%s/leave'}
INVITE_I18N_TITLE_KEY = '#' + INVITES_I18N_FILE + ':gui/titles/invite'
PREBATTLE_GUI_KEYS = {PREBATTLE_TYPE.SQUAD: 'squad',
 PREBATTLE_TYPE.COMPANY: 'company',
 PREBATTLE_TYPE.TRAINING: 'training',
 PREBATTLE_TYPE.CLAN: 'clan',
 PREBATTLE_TYPE.TOURNAMENT: 'tournament',
 PREBATTLE_TYPE.UNIT: 'unit'}
DEF_PREBATTLE_GUI_KEY = 'training'
ACCEPT_NOT_ALLOWED_I18N_STRING = {'undefinedPeriphery': i18n.makeString('#{0:>s}:invites/prebattle/acceptNotAllowed/undefinedPeriphery'.format(INVITES_I18N_FILE)),
 'otherPeriphery': i18n.makeString('#{0:>s}:invites/prebattle/acceptNotAllowed/otherPeriphery'.format(INVITES_I18N_FILE))}

def getLongDatetimeFormat(time):
    return BigWorld.wg_getLongDateFormat(time) + ' ' + BigWorld.wg_getLongTimeFormat(time)


class InviteFormatter(object):

    def getCtx(self, invite):
        return {'sender': invite.creatorFullName,
         'receiver': invite.receiverFullName}

    def getTypeName(self, _):
        return None

    def getTemplate(self, _):
        return None

    def format(self, invite):
        text = str()
        kargs = self.getCtx(invite)
        template = self.getTemplate(invite)
        typeName = self.getTypeName(invite)
        if template and typeName and kargs:
            if type(template) is types.TupleType:
                template = template[0] if invite.isPlayerSender() else template[1]
            template = template % typeName
            text = i18n.makeString(template, **kargs)
        return text


class PrbInviteTextFormatter(InviteFormatter):

    def getTypeName(self, invite):
        return PREBATTLE_GUI_KEYS.get(invite.type, DEF_PREBATTLE_GUI_KEY)

    def getTemplate(self, invite):
        return PRB_INVITE_TEXT_I18N_KEYS.get(invite.state, DEFAULT_INVITE_I18N_TEXT_KEY)


class PrbInviteLinkFormatter(PrbInviteTextFormatter):

    def format(self, invite):
        link = ''
        text = super(PrbInviteLinkFormatter, self).format(invite)
        if text:
            link = makeHtmlString('html_templates:lobby/prebattle', 'inviteLinkFormat', {'id': invite.id,
             'message': text,
             'sentAt': getLongDatetimeFormat(invite.createTime)})
        return link


class PrbInviteTitleFormatter(PrbInviteTextFormatter):

    def format(self, _):
        return i18n.makeString(INVITE_I18N_TITLE_KEY)


class AutoInviteTextFormatter(object):

    def format(self, invite):
        return u'%s, %s' % (unicode(getPrebattleFullDescription(invite.description), 'utf-8'), unicode(getBattleSessionStartTimeString(invite.startTime), 'utf-8'))


class _PrbInviteInfo(object):

    @prbDispatcherProperty
    def prbDispatcher(self):
        return None

    def getAcceptNotAllowedNote(self, prbType, peripheryID, isInviteActive=True, isAlreadyJoined=False):
        text = ''
        isAnotherPeriphery = g_lobbyContext.isAnotherPeriphery(peripheryID)
        if isAnotherPeriphery and isInviteActive:
            host = g_lobbyContext.getPeripheryName(peripheryID)
            if host:
                text = ACCEPT_NOT_ALLOWED_I18N_STRING['otherPeriphery'] % host
            else:
                text = ACCEPT_NOT_ALLOWED_I18N_STRING['undefinedPeriphery']
        if isAlreadyJoined:
            key = '#{0:>s}:invites/prebattle/acceptNotAllowed/{1:>s}AlreadyJoined'
            text = i18n.makeString(key.format(INVITES_I18N_FILE, PREBATTLE_GUI_KEYS.get(prbType, DEF_PREBATTLE_GUI_KEY)))
        return text

    def getNoteText(self, peripheryID):
        note = ''
        hasModalEntity, prbType = self.prbDispatcher.getFunctionalState()
        isAnotherPeriphery = g_lobbyContext.isAnotherPeriphery(peripheryID)
        if hasModalEntity and prbType:
            prbName = PREBATTLE_GUI_KEYS.get(prbType, DEF_PREBATTLE_GUI_KEY)
            if isAnotherPeriphery:
                host = g_lobbyContext.getPeripheryName(peripheryID) or ''
                note = i18n.makeString('#{0:>s}:invites/note/{1:>s}/leave_and_change'.format(INVITES_I18N_FILE, prbName), host=host)
            else:
                note = i18n.makeString('#{0:>s}:invites/note/{1:>s}/leave'.format(INVITES_I18N_FILE, prbName))
        elif isAnotherPeriphery:
            host = g_lobbyContext.getPeripheryName(peripheryID) or ''
            note = i18n.makeString('#{0:>s}:invites/note/server_change'.format(INVITES_I18N_FILE), host=host)
        return note

    def as_dict(self):
        raise NotImplementedError


class PrbReceivedInviteInfo(_PrbInviteInfo):

    def __init__(self, inviteID):
        self.__inviteID = inviteID

    @prbInvitesProperty
    def prbInvites(self):
        return None

    def getID(self):
        return self.__inviteID

    def getTitle(self):
        return PrbInviteTitleFormatter().format(None)

    def as_dict(self):
        invite, _ = self.prbInvites.getReceivedInvite(self.__inviteID)
        canAccept = self.prbInvites.canAcceptInvite(invite)
        canDecline = self.prbInvites.canDeclineInvite(invite)
        text = PrbInviteTextFormatter().format(invite)
        if canAccept:
            note = self.getNoteText(invite.peripheryID)
        else:
            note = self.getAcceptNotAllowedNote(invite.type, invite.peripheryID, invite.isActive(), invite.alreadyJoined)
        isButtonVisible = self.__inviteID and (canAccept or canDecline)
        result = {'id': self.__inviteID,
         'text': text,
         'comment': invite.comment,
         'note': note,
         'canAccept': canAccept,
         'canDecline': canDecline,
         'isAcceptVisible': isButtonVisible,
         'isDeclineVisible': isButtonVisible}
        return result


class PrbAutoInviteInfo(_PrbInviteInfo):

    def __init__(self, prbID):
        self.__prbID = prbID

    @prbAutoInvitesProperty
    def prbAutoInvites(self):
        return None

    def getID(self):
        return self.__prbID

    def getTitle(self):
        return PrbInviteTitleFormatter().format(None)

    def as_dict(self):
        invite = self.prbAutoInvites.getInvite(self.__prbID)
        canAccept = self.prbAutoInvites.canAcceptInvite(invite)
        text = AutoInviteTextFormatter().format(invite)
        if canAccept:
            note = self.getNoteText(invite.peripheryID)
        else:
            note = self.getAcceptNotAllowedNote(invite.prbType, invite.peripheryID)
        result = {'id': self.__prbID,
         'text': text,
         'comment': '',
         'note': note,
         'canAccept': canAccept,
         'canDecline': True,
         'isAcceptVisible': True,
         'isDeclineVisible': False}
        return result