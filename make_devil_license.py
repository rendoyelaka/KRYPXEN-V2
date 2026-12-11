# -*- coding: utf-8 -*-
# Create: DEVIL license (30d, hwid_lock) + username account, bind card -> account  (fixed: pass token header)
import sys, json, urllib.request
sys.path.insert(0, r'C:\CBX\02_normal_server')

BASE = 'http://127.0.0.1:8443'
ADMIN_PWD = 'Kx!Auth#2026'

def api(path, payload, hdr=None):
    h = {'Content-Type': 'application/json'}
    if hdr:
        h.update(hdr)
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), headers=h)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

tok = api('/admin/api/login', {'pwd': ADMIN_PWD})['token']
H = {'X-Admin-Token': tok}

# 1) generate the DEVIL card
g = api('/admin/api/card/gen', {'count': 1, 'days': 30, 'hwid_lock': True,
                                'batch': 'devil-user1', 'note': 'DEVIL user1 first-machine bind'}, H)
key = g['codes'][0]
print('license:', key)

# 2) create the account (days=0 -> timer starts on first login via card activation)
a = api('/admin/api/account/add', {'username': 'deviluser1', 'pwd': 'Devil@2026Kx',
                                   'days': 0, 'hwid_lock': True,
                                   'note': 'DEVIL license user'}, H)
print('account add:', a)

# 3) bind card -> account (direct DB)
from models import Session, Account, Card
with Session() as s:
    acc = s.query(Account).filter(Account.username == 'deviluser1').first()
    card = s.query(Card).filter(Card.code == key).first()
    card.account_id = acc.id
    s.add(card)
    s.commit()
    print('bound: card id=%s -> account id=%s (%s)' % (card.id, acc.id, acc.username))
    print('verify: card used=%s account_id=%s | account expire_at=%s hwid_lock=%s pwd=%s' % (
        card.used, card.account_id, acc.expire_at, acc.hwid_lock, bool(acc.pwd_hash)))
