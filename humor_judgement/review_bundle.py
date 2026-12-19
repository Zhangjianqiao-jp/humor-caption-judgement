"""Export only an anonymous public packet and its verified images into one HTML."""
import base64
import hashlib
import json
import re
from pathlib import Path
from .core import validate_packet


def export_review(public, web_source, out, max_bytes=64*1024*1024):
    if type(max_bytes) is not int or max_bytes < 1:
        raise ValueError("Bundle size limit must be a positive integer")
    public, web_source = Path(public).resolve(), Path(web_source)
    packet = json.loads((public / "packet.json").read_text(encoding="utf-8"))
    validate_packet(packet)
    if not packet["tasks"]:
        raise ValueError("Empty review packet")
    assets, total = {}, 0
    types = {"png":"image/png", "jpg":"image/jpeg", "jpeg":"image/jpeg", "webp":"image/webp", "gif":"image/gif"}
    for task in packet["tasks"]:
        name = task["image"]
        if not re.fullmatch(r"assets/[A-Za-z0-9_-]+\.(png|jpg|jpeg|webp|gif)", name):
            raise ValueError("Unsafe image path in packet")
        path = (public / name).resolve()
        if not path.is_relative_to(public):
            raise ValueError("Image resolves outside public directory")
        if name not in assets:
            total += path.stat().st_size
            if total*4//3 > max_bytes:
                raise ValueError("Review bundle exceeds size limit")
            raw = path.read_bytes()
            mime = types[path.suffix.lower().lstrip(".")]
            assets[name] = (hashlib.sha256(raw).hexdigest(), "data:"+mime+";base64,"+base64.b64encode(raw).decode("ascii"))
        if assets[name][0] != task["image_sha256"]:
            raise ValueError("Image bytes do not match packet hash")
    payload = json.dumps({"packet":packet, "assets":{k:v[1] for k,v in assets.items()}}, ensure_ascii=True,
                         separators=(",",":"), allow_nan=False).replace("<", "\\u003c")
    html = (web_source / "index.html").read_text(encoding="utf-8")
    css = (web_source / "style.css").read_text(encoding="utf-8")
    app = (web_source / "app.js").read_text(encoding="utf-8")
    app = re.sub(r"</script", r"<\\/script", app, flags=re.I)
    css = re.sub(r"</style", r"<\\/style", css, flags=re.I)
    html = html.replace('<link rel="stylesheet" href="style.css">', '<style>'+css+'</style>')
    html = html.replace('<script src="app.js" defer></script>', '')
    if 'src="app.js"' in html or 'href="style.css"' in html:
        raise ValueError("Unexpected web template; refuse incomplete export")
    script = '<script>window.HCJ_EMBEDDED_REVIEW='+payload+';</script><script>'+app+'</script>'
    html = html.replace('</body>', script+'</body>')
    size = len(html.encode("utf-8"))
    if size > max_bytes:
        raise ValueError("Review bundle exceeds size limit")
    with open(out, "x", encoding="utf-8") as handle:
        handle.write(html)
    return {"packet_sha256":packet["packet_sha256"], "tasks":len(packet["tasks"]),
            "images":len(assets), "html_bytes":size}
