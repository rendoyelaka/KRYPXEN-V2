# -*- coding: utf-8 -*-
# Diagnostic patch 2: capture RAW body + content-type on build-key rejection
import io
path = r'C:\CBX\02_normal_server\build.py'
with io.open(path, 'r', encoding='utf-8') as f:
    src = f.read()

old = (
    '        _log("build", "\u62d2\u7edd: \u6784\u5efa\u5bc6\u94a5\u9519\u8bef ip=%s submitted=%r fields=%s" % (_ip(), pwd[:80], sorted(fields.keys())))\n'
    '        return jsonify({"error": "build key invalid"}), 403\n'
)
new = (
    '        try:\n'
    '            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_buildbody.log"), "ab") as _bf:\n'
    '                _bf.write(b"\\n==== " + str(time.time()).encode() + b" ctype=" + (request.headers.get("Content-Type") or "").encode() + b" hdrs=" + str(dict(request.headers)).encode("utf-8", "replace")[:800] + b"\\nRAW[:900]=" + read_raw_body()[:900] + b"\\n")\n'
    '        except Exception:\n'
    '            pass\n'
    '        _log("build", "\u62d2\u7edd: \u6784\u5efa\u5bc6\u94a5\u9519\u8bef ip=%s submitted=%r fields=%s" % (_ip(), pwd[:80], sorted(fields.keys())))\n'
    '        return jsonify({"error": "build key invalid"}), 403\n'
)
assert old in src, 'rejection anchor missing'
src = src.replace(old, new)

# make sure os/time are available (server.py already imports them, but be safe)
if '\nimport os\n' not in src and 'import os' not in src.split('\n\n')[0]:
    pass  # build.py runs inside server.py namespace, os/time already imported

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(src)
print('build.py patched: raw body capture on rejection')
