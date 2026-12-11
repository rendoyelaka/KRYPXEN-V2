# -*- coding: utf-8 -*-
# Diagnostic patch: log the submitted build key on rejection
import io
path = r'C:\CBX\02_normal_server\build.py'
with io.open(path, 'r', encoding='utf-8') as f:
    src = f.read()

old = (
    '        _log("build", "\u62d2\u7edd: \u6784\u5efa\u5bc6\u94a5\u9519\u8bef ip=%s" % _ip())\n'
    '        return jsonify({"error": "build key invalid"}), 403\n'
)
new = (
    '        _log("build", "\u62d2\u7edd: \u6784\u5efa\u5bc6\u94a5\u9519\u8bef ip=%s submitted=%r fields=%s" % (_ip(), pwd[:80], sorted(fields.keys())))\n'
    '        return jsonify({"error": "build key invalid"}), 403\n'
)
assert old in src, 'build-key rejection anchor missing'
src = src.replace(old, new)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(src)
print('build.py patched: submitted key will be logged on rejection')
