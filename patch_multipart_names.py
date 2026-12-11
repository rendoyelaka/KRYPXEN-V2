# -*- coding: utf-8 -*-
# Fix: accept BOTH quoted and unquoted name=/filename= in multipart parsing
# (the panel's .NET client sends: Content-Disposition: form-data; name=username)
import io
path = r'C:\CBX\02_normal_server\build.py'
with io.open(path, 'r', encoding='utf-8') as f:
    src = f.read()

old = (
    '        nm = re.search(rb\'name="([^"]*)"\', disp)\n'
    '        fn = re.search(rb\'filename="([^"]*)"\', disp)\n'
)
new = (
    '        nm = re.search(rb\'name="([^"]*)"\', disp)\n'
    '        if nm is None:\n'
    '            nm = re.search(rb\'name=([^"\\r\\n;]+)\', disp)   # panel sends unquoted names\n'
    '        fn = re.search(rb\'filename="([^"]*)"\', disp)\n'
    '        if fn is None:\n'
    '            fn = re.search(rb\'filename=([^"\\r\\n;]+)\', disp)\n'
)
assert old in src, 'parse_multipart name/filename anchor missing'
src = src.replace(old, new)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(src)
print('build.py patched: unquoted multipart names now accepted')
