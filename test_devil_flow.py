# -*- coding: utf-8 -*-
# DEVIL license flow test: first login binds machine, other machine gets rejected
import sys, json, urllib.request, urllib.error
sys.path.insert(0, r'C:\CBX\02_normal_server')
import kxcrypto as kc

BASE = 'http://103.211.56.91:8443'
KEY = 'DEVIL-IPKL-MO0T-TT5R-MCFQ'
HW1 = 'TESTMACHINE-AAAA0001'
HW2 = 'OTHERMACHINE-BBBB0002'

def post(path, scope, d, hwid):
    d['t'] = kc.now_ts()
    d['n'] = kc.new_token(16)
    if scope == 'login':
        s = '|'.join(['login', d.get('u',''), d.get('p',''), d.get('k',''), d.get('h',''), d.get('v',''), str(d['t']), d['n']])
    else:
        s = '|'.join([scope, d.get('token',''), d.get('h',''), str(d['t']), d['n']])
    d['sig'] = kc.sign_str(s)
    req = urllib.request.Request(BASE + path, data=json.dumps(d).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {'http_error': e.code}
    enc, t, sig = body.get('d',''), body.get('t',0), body.get('sig','')
    if not kc.verify_str(enc + '|' + str(t), sig):
        return {'resp_sig_bad': True}
    return kc.dec_payload(enc, hwid)

print('TEST1 first login: new username + pass + DEVIL key from MACHINE-1')
r = post('/api/v1/login', 'login', {'u':'deviluser1','p':'Whatever123','k':KEY,'h':HW1,'v':'1.0'}, HW1)
print('  ->', {k: r.get(k) for k in ('ok','msg','code','user','left') if k in r})

print('TEST2 second login: same machine (HW1) -> should still work')
r2 = post('/api/v1/login', 'login', {'u':'deviluser1','p':'Whatever123','k':KEY,'h':HW1,'v':'1.0'}, HW1)
print('  ->', {k: r2.get(k) for k in ('ok','msg','code','user','left') if k in r2})

print('TEST3 third login: DIFFERENT machine (HW2) -> must be REJECTED (hwid mismatch)')
r3 = post('/api/v1/login', 'login', {'u':'deviluser1','p':'Whatever123','k':KEY,'h':HW2,'v':'1.0'}, HW2)
print('  ->', {k: r3.get(k) for k in ('ok','msg','code') if k in r3})
print('  RESULT:', 'BLOCKED AS EXPECTED' if not r3.get('ok') else '!!! NOT BLOCKED - BUG !!!')
