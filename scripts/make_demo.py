"""Original raster drawings, fictional captions, no experimental ratings. Stdlib only."""
import json
import struct
import sys
import zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from humor_judgement.core import prepare, digest, write_json


def draw(path, variant):
    w, h = 640, 360
    pixels = [bytearray([248, 249, 252] * w) for _ in range(h)]
    ink, orange, blue = (30, 46, 68), (212, 91, 49), (71, 107, 160)
    def dot(x, y, color, radius=2):
        for yy in range(max(0, y-radius), min(h, y+radius+1)):
            for xx in range(max(0, x-radius), min(w, x+radius+1)):
                if (xx-x)**2+(yy-y)**2 <= radius**2:
                    pixels[yy][xx*3:xx*3+3] = bytes(color)
    def line(x1, y1, x2, y2, color=ink, width=2):
        n = max(abs(x2-x1), abs(y2-y1), 1)
        for i in range(n+1):
            dot(round(x1+(x2-x1)*i/n), round(y1+(y2-y1)*i/n), color, width)
    def circle(x, y, r, color=ink):
        import math
        for i in range(720):
            a = i * math.pi/360
            dot(round(x+r*math.cos(a)), round(y+r*math.sin(a)), color, 2)
    def rect(x,y,x2,y2,color=ink):
        line(x,y,x2,y,color);line(x2,y,x2,y2,color);line(x2,y2,x,y2,color);line(x,y2,x,y,color)
    line(50,302,590,302, (171,184,201),1)
    if variant == 0:
        # Two people in a meeting; wall clock with many hands.
        rect(165,220,490,235);line(185,235,175,300);line(470,235,480,300)
        for x,c in [(215,blue),(440,orange)]:
            circle(x,143,24,c);line(x,168,x,215,c);line(x,183,x+35,215,c);line(x,183,x-25,215,c)
        circle(325,90,44);line(325,90,325,58,orange);line(325,90,350,105,orange);line(325,90,300,111,orange)
        rect(297,175,360,216,blue);line(290,218,368,218,blue)
    elif variant == 1:
        # Human taking a robot for a walk.
        circle(215,110,24,blue);line(215,135,215,223,blue);line(215,223,185,298,blue);line(215,223,246,298,blue)
        line(215,158,265,185,blue);line(265,185,410,239,orange)
        rect(410,221,510,271);rect(425,190,490,220);circle(438,204,3,orange);circle(475,204,3,orange)
        circle(430,287,13);circle(490,287,13);line(457,189,457,172);circle(457,168,5,orange)
    else:
        # A cat next to laptop, on a desk.
        rect(140,245,510,260);line(165,260,160,300);line(490,260,495,300)
        rect(320,152,465,240,blue);line(306,244,480,244,blue)
        circle(235,183,35,orange);line(207,160,208,128,orange);line(208,128,230,149,orange);line(245,149,266,126,orange);line(266,126,265,161,orange)
        circle(224,179,3);circle(246,179,3);line(233,193,240,193);line(218,215,205,243,orange);line(250,215,269,243,orange)
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    data=b"".join(b"\x00"+row for row in pixels)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b""))


def main():
    root=Path(__file__).resolve().parents[1]
    folder=root/"runs/demo_source"
    folder.mkdir(parents=True, exist_ok=True)
    cfg=json.loads((root/"configs/pairwise.json").read_text())
    cfg.update(dataset="illustrative-demo",split="demo",n=1,trials=1,min_raters=1)
    captions=[("Let's schedule a meeting to discuss why we have so many meetings.","The meeting has three hands on the clock, and still no time."),
              ("He asked for an emotional support bot. This one needs charging support.","A man walks his robot in the park."),
              ("The cat has taken over IT. Every ticket is now marked 'nap pending'.","A cat sits beside a laptop.")]
    rows=[]
    for i,pair in enumerate(captions):
        path=folder/(str(i)+".png");draw(path,i)
        for system,caption in zip(cfg["systems"],pair):
            rows.append(dict(image_id="demo-"+str(i),system_id=system,trial=0,seed=42,caption=caption,valid=True,image_path=str(path),**{k:cfg[k] for k in ("dataset","split","language","culture")}))
    run=root/"runs/demo"
    prepare(rows,cfg,run)
    packet=json.loads((run/"public/packet.json").read_text())
    packet.pop("packet_sha256");packet["demo"]=True;packet["packet_sha256"]=digest(packet)
    # Keep the local demo run compatible with ratings exported from the website.
    (run/"public/packet.json").write_text(json.dumps(packet,ensure_ascii=False,indent=2)+"\n")
    manifest=json.loads((run/"manifest.json").read_text())
    manifest["packet_sha256"]=packet["packet_sha256"]
    (run/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    import shutil
    shutil.copytree(run/"public/assets",root/"web/assets",dirs_exist_ok=True)
    write_json(root/"web/packet.json",packet)
    print("Demo built; no ratings or experiment results were created.")


if __name__=="__main__":main()
