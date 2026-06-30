# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/account_helpers/diff_utils.py
# Compiled at: 2014-01-21 04:52:33


def synchronizeDicts(diff, cache):
    keys_r, keys_d, keys_u = [], [], []
    for k in diff.iterkeys():
        if isinstance(k, tuple):
            if k[1] == '_r':
                keys_r.append(k)
                continue
            elif k[1] == '_d':
                keys_d.append(k)
                continue
        keys_u.append(k)

    for key_r in keys_r:
        cache[key_r[0]] = diff[key_r]

    for key_d in keys_d:
        value = cache.get(key_d[0], None)
        if value:
            value.difference_update(diff[key_d])

    for key_u in keys_u:
        value = diff[key_u]
        if value is None:
            cache.pop(key_u, None)
        if isinstance(value, dict):
            synchronizeDicts(value, cache.setdefault(key_u, {}))
        if isinstance(value, set):
            cache.setdefault(key_u, set()).update(value)
        else:
            cache[key_u] = value

    return