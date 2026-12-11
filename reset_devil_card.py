# -*- coding: utf-8 -*-
# Reset the DEVIL card to factory-fresh state after the flow test
import sys
sys.path.insert(0, r'C:\CBX\02_normal_server')
from models import Session, Account, Card, Session_, Log
import time

KEY = 'DEVIL-IPKL-MO0T-TT5R-MCFQ'
with Session() as s:
    c = s.query(Card).filter(Card.code == KEY).first()
    print('card found id=%s used=%s account_id=%s bound=%s' % (c.id, c.used, c.account_id, c.bound_hwid))
    # remove test account
    a = s.query(Account).filter(Account.username == 'deviluser1').first()
    if a is not None:
        for sess in s.query(Session_).filter(Session_.account_id == a.id).all():
            s.delete(sess)
        s.delete(a)
        print('test account deviluser1 deleted')
    # factory-reset the card
    c.used = 0
    c.account_id = 0
    c.activated_at = 0
    c.bound_hwid = ''
    c.used_by_ip = ''
    s.add(c)
    s.commit()
    c2 = s.query(Card).filter(Card.code == KEY).first()
    print('card reset OK: used=%s account_id=%s bound_hwid=%r' % (c2.used, c2.account_id, c2.bound_hwid))
