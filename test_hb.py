# -*- coding: utf-8 -*-
# Heartbeat verification with a FRESH token (no kick in between) + logout test
import sys, json, urllib.request, urllib.error
sys.path.insert(0, r'C:\CBX\02_normal_server')
import kxcrypto as kc

BASE = 'http://103.211.56.91:8443'
HWID = '0B74C6663DF1685C3EAB9CD14DF21FB0'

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
        return {'http_error': e.code, 'body': e.read().decode()[:150]}
    enc, t, sig = body.get('d',''), body.get('t',0), body.get('sig','')
    if not kc.verify_str(enc + '|' + str(t), sig):
        return {'resp_sig_bad': True}
    return kc.dec_payload(enc, hwid)

r = post('/api/v1/login', 'login', {'u':'vipuser1','p':'Vip@2026Kx','k':'CBX404-K8MZ-DFMX-HFOY-KXSJ','h':HWID,'v':'1.0'}, HWID)
tok = r.get('token','')
print('login ->', r.get('ok'), r.get('msg'), '| token:', tok[:10] + '...')

if tok:
    hb = post('/api/v1/heartbeat', 'hb', {'token':tok,'h':HWID}, HWID)
    print('heartbeat ->', {k: hb.get(k) for k in ('ok','msg','code','left') if k in hb})
    lo = post('/api/v1/logout', 'logout', {'token':tok,'h':HWID}, HWID)
    print('logout   ->', {k: lo.get(k) for k in ('ok','msg','code') if k in lo})
