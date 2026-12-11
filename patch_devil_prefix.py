# -*- coding: utf-8 -*-
# DEVIL prefix + v2 auto-open for brand-new username + fresh key (fixed anchors)
import io

# ---------- server.py ----------
p1 = r'C:\CBX\02_normal_server\server.py'
with io.open(p1, 'r', encoding='utf-8') as f:
    src = f.read()

old_prefix = 'CARD_PREFIX = "CBX404"'
new_prefix = 'CARD_PREFIX = "DEVIL"'
assert old_prefix in src, 'CARD_PREFIX anchor missing'
src = src.replace(old_prefix, new_prefix)

# note: file stores note="\u5361..." as LITERAL escape text -> use \\u in this script
old3 = (
    '        # 3) \u5168\u65b0\u5361\u5bc6 -> \u81ea\u52a8\u5f00\u6237 (\u5361\u5bc6\u5373\u8d26\u53f7)\n'
    '        if a is None and card is not None:\n'
    '            a = Account(username=card.code, card_code=card.code,\n'
    '                        hwid_lock=card.hwid_lock, created_at=now(),\n'
    '                        note="\\u5361\\u5bc6\\u81ea\\u52a8\\u5f00\\u6237")\n'
    '            s.add(a)\n'
    '            s.flush()\n'
    '            card.account_id = a.id\n'
    '            s.add(card)\n'
    '            add_log("openacc", a.username, hwid, "auto account from card")\n'
)
new3 = (
    '        # 3) \u5168\u65b0\u5361\u5bc6 -> \u81ea\u52a8\u5f00\u6237 (\u5361\u5bc6\u5373\u8d26\u53f7)\n'
    '        if a is None and card is not None:\n'
    '            a = Account(username=card.code, card_code=card.code,\n'
    '                        hwid_lock=card.hwid_lock, created_at=now(),\n'
    '                        note="\\u5361\\u5bc6\\u81ea\\u52a8\\u5f00\\u6237")\n'
    '            s.add(a)\n'
    '            s.flush()\n'
    '            card.account_id = a.id\n'
    '            s.add(card)\n'
    '            add_log("openacc", a.username, hwid, "auto account from card")\n'
    '        elif a is None and card is None and key_extra:\n'
    '            # v2: brand-new username + fresh key in k -> auto-open with typed name\n'
    '            k2 = s.query(Card).filter(Card.code == key_extra).first()\n'
    '            if k2 is not None and not k2.banned and not k2.used:\n'
    '                uname = ident if ident != k2.code else k2.code\n'
    '                a = Account(username=uname, card_code=k2.code,\n'
    '                            hwid_lock=k2.hwid_lock, created_at=now(),\n'
    '                            note="\\u5361\\u5bc6\\u81ea\\u52a8\\u5f00\\u6237")\n'
    '                s.add(a)\n'
    '                s.flush()\n'
    '                k2.account_id = a.id\n'
    '                s.add(k2)\n'
    '                card = k2\n'
    '                add_log("openacc", a.username, hwid, "auto account from card (v2)")\n'
)
assert old3 in src, 'auto-open anchor missing'
src = src.replace(old3, new3)

with io.open(p1, 'w', encoding='utf-8') as f:
    f.write(src)

# ---------- static/app.js (admin UI display) ----------
p2 = r'C:\CBX\02_normal_server\static\app.js'
with io.open(p2, 'r', encoding='utf-8') as f:
    js = f.read()
old_js = "const CARD_PREFIX = 'CBX404';"
new_js = "const CARD_PREFIX = 'DEVIL';"
assert old_js in js, 'app.js prefix anchor missing'
js = js.replace(old_js, new_js)
with io.open(p2, 'w', encoding='utf-8') as f:
    f.write(js)

print('patched: server.py CARD_PREFIX=DEVIL + v2 auto-open; app.js prefix=DEVIL')
