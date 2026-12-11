# -*- coding: utf-8 -*-
import io
with io.open(r'C:\CBX\02_normal_server\server.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
# find the auto-open block
for i, ln in enumerate(lines):
    if 'auto account from card' in ln or ('\u5168\u65b0\u5361\u5bc6' in ln):
        for j in range(max(0, i-2), min(len(lines), i+12)):
            print(j+1, repr(lines[j]))
        print('---')
