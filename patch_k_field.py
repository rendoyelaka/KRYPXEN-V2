# -*- coding: utf-8 -*-
# One-shot patch: add v2 'k' (license key) support to CBX normal server
import io

path = r'C:\CBX\02_normal_server\server.py'
with io.open(path, 'r', encoding='utf-8') as f:
    src = f.read()

# --- 1) req_sig_string: include k field when present ---
old1 = (
    '    if scope == "login":\n'
    '        return "|".join(["login", g("u"), g("p"), g("h"), g("v"), g("t"), g("n")])\n'
    '    return "|".join([scope, g("token"), g("h"), g("t"), g("n")])\n'
)
new1 = (
    '    if scope == "login":\n'
    '        if "k" in d:\n'
    '            # v2 protocol: license key field k sits between p and h\n'
    '            return "|".join(["login", g("u"), g("p"), g("k"), g("h"), g("v"), g("t"), g("n")])\n'
    '        return "|".join(["login", g("u"), g("p"), g("h"), g("v"), g("t"), g("n")])\n'
    '    return "|".join([scope, g("token"), g("h"), g("t"), g("n")])\n'
)
assert old1 in src, "req_sig_string anchor missing"
src = src.replace(old1, new1)

# --- 2) api_login: read k; fall back to key-as-identity ---
old2 = (
    '    ident = (d.get("u") or "").strip()\n'
    '    pwd = d.get("p") or ""\n'
    '    ver = (d.get("v") or "").strip()\n'
    '    if not hwid or not ident:\n'
)
new2 = (
    '    ident = (d.get("u") or "").strip()\n'
    '    pwd = d.get("p") or ""\n'
    '    key_extra = (d.get("k") or "").strip()\n'
    '    ver = (d.get("v") or "").strip()\n'
    '    if not ident and key_extra:\n'
    '        ident = key_extra          # panel may send only the key\n'
    '    if not hwid or not ident:\n'
)
assert old2 in src, "api_login ident anchor missing"
src = src.replace(old2, new2)

# --- 3) api_login: attach the k-card when logging in by username ---
old3 = (
    '        if card is None:\n'
    '            a = s.query(Account).filter(Account.username == ident).first()\n'
    '            if a is not None and a.pwd_hash and not kc.check_pwd(pwd, a.pwd_hash):\n'
    '                add_log("login", ident, hwid, "bad password")\n'
    '                return err_resp("\\u5bc6\\u7801\\u9519\\u8bef", 3, hwid)\n'
)
new3 = (
    '        if card is None:\n'
    '            a = s.query(Account).filter(Account.username == ident).first()\n'
    '            if a is not None and a.pwd_hash and not kc.check_pwd(pwd, a.pwd_hash):\n'
    '                add_log("login", ident, hwid, "bad password")\n'
    '                return err_resp("\\u5bc6\\u7801\\u9519\\u8bef", 3, hwid)\n'
    '            # v2: username login may carry the license key in k -> attach it\n'
    '            if a is not None and key_extra:\n'
    '                k2 = s.query(Card).filter(Card.code == key_extra).first()\n'
    '                if k2 is not None and not k2.banned and k2.account_id in (None, a.id):\n'
    '                    if k2.account_id is None:\n'
    '                        k2.account_id = a.id\n'
    '                    card = k2\n'
)
assert old3 in src, "api_login card-attach anchor missing"
src = src.replace(old3, new3)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(src)
print('server.py patched OK: v2 k-field support (sig + identity + card attach)')
