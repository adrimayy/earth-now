"""Stand-in for the AWS Terrain Tiles ("terrarium") server, for testing height tiles without the network.

GET /t/{z}/{x}/{y}.png  ->  a 256x256 Web-Mercator tile, height in metres coded as (R*256 + G + B/256) - 32768.
Heights are the app's own 5 km height map (tex/dem8k.png), smoothly enlarged, plus invented ridges and valleys
below that scale so that close-up relief has something to show; sea is given a shallow negative depth.
The invented detail is NOT real terrain: this is for checking that tiles load, line up and are traced correctly.
"""
import io, math, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
DEM = np.asarray(Image.open('/home/claude/globe/v2/tex/dem8k.png').convert('L'), dtype=np.float32)*(6400.0/255.0)   # metres
H, W = DEM.shape


def base(lat, lon):                         # bilinear from the 5 km map (lat, lon in degrees, arrays)
    x = (lon + 180.0)/360.0*W - 0.5; y = (90.0 - lat)/180.0*H - 0.5
    x0 = np.floor(x).astype(int); y0 = np.clip(np.floor(y).astype(int), 0, H - 2)
    fx = x - x0; fy = np.clip(y - y0, 0, 1)
    a = DEM[y0, x0 % W]; b = DEM[y0, (x0 + 1) % W]; c = DEM[y0 + 1, x0 % W]; d = DEM[y0 + 1, (x0 + 1) % W]
    return (a*(1 - fx) + b*fx)*(1 - fy) + (c*(1 - fx) + d*fx)*fy


def noise(x, y):                            # smooth value noise in [0, 1]
    xi = np.floor(x); yi = np.floor(y); fx = x - xi; fy = y - yi
    fx = fx*fx*(3 - 2*fx); fy = fy*fy*(3 - 2*fy)
    def h(a, b):
        return np.modf(np.sin(a*127.1 + b*311.7)*43758.5453)[0] % 1.0
    return (h(xi, yi)*(1 - fx) + h(xi + 1, yi)*fx)*(1 - fy) + (h(xi, yi + 1)*(1 - fx) + h(xi + 1, yi + 1)*fx)*fy


def heights(z, x, y, n=256):
    px = (x + (np.arange(n) + 0.5)/n)/2**z; py = (y + (np.arange(n) + 0.5)/n)/2**z
    lon = px*360.0 - 180.0; lat = np.degrees(np.arctan(np.sinh(math.pi*(1 - 2*py))))
    LON, LAT = np.meshgrid(lon, lat)
    b = base(LAT, LON)
    r = np.zeros_like(b); f = 20.0; a = 1.0                 # ridged detail from ~5 km down to ~80 m
    for _ in range(6):
        r += a*(1.0 - np.abs(2.0*noise(LON*f, LAT*f) - 1.0)); f *= 2.03; a *= 0.5
    land = np.clip(b/60.0, 0, 1)
    return np.where(b > 1.0, np.maximum(1.0, b + land*(r - 1.0)*min(600.0, 0.35*float(b.max()) + 80.0)), -30.0 - 40.0*r)


def tile(z, x, y):
    h = heights(z, x, y); v = np.clip(h + 32768.0, 0, 65535.996)
    rgb = np.stack([np.floor(v/256), np.floor(v) % 256, np.floor((v - np.floor(v))*256)], axis=-1).astype(np.uint8)
    buf = io.BytesIO(); Image.fromarray(rgb, 'RGB').save(buf, 'PNG'); return buf.getvalue()


class Hd(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            p = self.path.split('?')[0].strip('/').split('/')
            z, x, y = int(p[1]), int(p[2]), int(p[3].split('.')[0]); body = tile(z, x, y); self.send_response(200)
            self.send_header('Content-Type', 'image/png')
        except Exception:
            body = b'not found'; self.send_response(404)
        self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8771), Hd).serve_forever()
