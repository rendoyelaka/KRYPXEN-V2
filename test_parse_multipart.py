# -*- coding: utf-8 -*-
# Unit test: parse the panel's EXACT captured multipart format with the patched parser
import re

def parse_multipart(raw, ctype):
    m = re.search(r'boundary="?([^";]+)"?', ctype or "")
    if not m:
        return []
    bnd = m.group(1).encode("latin1")
    parts = []
    for chunk in raw.split(b"--" + bnd):
        chunk = chunk.lstrip(b"\r\n")
        if not chunk or chunk.startswith(b"--"):
            continue
        if chunk.endswith(b"\r\n"):
            chunk = chunk[:-2]
        if b"\r\n\r\n" not in chunk:
            continue
        head, body = chunk.split(b"\r\n\r\n", 1)
        cfg = {}
        lines = head.split(b"\r\n")
        disp = b""
        for ln in lines:
            if ln.lower().startswith(b"content-disposition:"):
                disp = ln
            elif ln.lower().startswith(b"content-type:"):
                cfg["ctype"] = ln.split(b":", 1)[1].strip().decode("latin1")
        nm = re.search(rb'name="([^"]*)"', disp)
        if nm is None:
            nm = re.search(rb'name=([^"\r\n;]+)', disp)   # panel sends unquoted names
        fn = re.search(rb'filename="([^"]*)"', disp)
        if fn is None:
            fn = re.search(rb'filename=([^"\r\n;]+)', disp)
        cfg["name"] = nm.group(1).decode("utf-8", "replace") if nm else ""
        cfg["filename"] = fn.group(1).decode("utf-8", "replace") if fn else ""
        cfg["data"] = body
        parts.append(cfg)
    return parts

# panel's exact format (unquoted names)
raw = (
    b'--35a6c583-edba-4faf-b411-d64836f64d98\r\n'
    b'Content-Type: text/plain; charset=utf-8\r\n'
    b'Content-Disposition: form-data; name=username\r\n'
    b'\r\n'
    b'vipuser1\r\n'
    b'--35a6c583-edba-4faf-b411-d64836f64d98\r\n'
    b'Content-Type: text/plain; charset=utf-8\r\n'
    b'Content-Disposition: form-data; name=password\r\n'
    b'\r\n'
    b'KrypXen@Build2026\r\n'
    b'--35a6c583-edba-4faf-b411-d64836f64d98\r\n'
    b'Content-Type: text/plain; charset=utf-8\r\n'
    b'Content-Disposition: form-data; name=pkg_name\r\n'
    b'\r\n'
    b'net.dragonlink.fireapp\r\n'
    b'--35a6c583-edba-4faf-b411-d64836f64d98--\r\n'
)
ctype = 'multipart/form-data; boundary="35a6c583-edba-4faf-b411-d64836f64d98"'
parts = parse_multipart(raw, ctype)
fields = {p["name"]: p["data"].decode("utf-8") for p in parts if not p.get("filename")}
print('parsed fields:', fields)
assert fields.get('username') == 'vipuser1', 'username parse FAIL'
assert fields.get('password') == 'KrypXen@Build2026', 'password parse FAIL'
assert fields.get('pkg_name') == 'net.dragonlink.fireapp', 'pkg_name parse FAIL'

# standard quoted format must still work
raw2 = raw.replace(b'name=username', b'name="username"').replace(b'name=password', b'name="password"').replace(b'name=pkg_name', b'name="pkg_name"')
parts2 = parse_multipart(raw2, ctype)
fields2 = {p["name"]: p["data"].decode("utf-8") for p in parts2 if not p.get("filename")}
assert fields2.get('password') == 'KrypXen@Build2026', 'quoted format FAIL'
print('ALL PARSE TESTS PASS (unquoted + quoted)')
