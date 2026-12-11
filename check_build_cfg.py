# -*- coding: utf-8 -*-
import sqlite3, time
con = sqlite3.connect(r'C:\CBX\02_normal_server\data\kauth.db')
con.row_factory = sqlite3.Row
print('--- last 20 logs (all kinds, newest first) ---')
for r in con.execute("select ts, kind, account, ip, hwid, detail from logs order by id desc limit 20").fetchall():
    print(' ', time.strftime('%m-%d %H:%M:%S', time.localtime(r['ts'] or 0)), '|', r['kind'], '|', r['account'], '|', r['ip'], '|', (r['detail'] or '')[:150])
con.close()
