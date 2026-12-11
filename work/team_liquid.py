"""Render a seamless deformation of the frosted-glass kit's agate texture."""
from io import BytesIO
from math import ceil, cos, sin, tau
from pathlib import Path
from subprocess import PIPE, Popen
from zipfile import ZipFile

from PIL import Image, ImageOps


def render_liquid(work: Path):
    poster, movie = work/'team-liquid.webp', work/'team-liquid.mp4'
    source = work/'vp31147-source.zip'
    if all(p.exists() and p.stat().st_mtime > max(Path(__file__).stat().st_mtime, source.stat().st_mtime)
           for p in (poster, movie)):
        return poster, movie

    with ZipFile(source) as kit:
        tones = ImageOps.autocontrast(Image.open(BytesIO(kit.read('src/agate.webp'))).convert('L'))
    # Preserve the pronounced crests and fine mineral veins in the original plate.
    stops = [(0,(8,9,20)), (44,(15,18,37)), (96,(28,34,66)),
             (153,(57,60,99)), (201,(95,90,140)), (236,(145,126,164)), (255,(188,171,196))]
    palette = []
    for (lo,a),(hi,b) in zip(stops,stops[1:]):
        for level in range(lo,hi):
            palette.extend(round(x+(y-x)*(level-lo)/(hi-lo)) for x,y in zip(a,b))
    palette.extend(stops[-1][1])
    tones.putpalette(palette)
    plate = tones.convert('RGB')
    w,h = plate.size
    cols, rows = ceil(w/18), ceil(h/18)
    xs, ys = [round(i*w/cols) for i in range(cols+1)], [round(j*h/rows) for j in range(rows+1)]
    fps, duration = 24, 16
    pending = movie.with_suffix('.tmp.mp4')
    args = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
            '-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf','22',
            '-pix_fmt','yuv420p','-movflags','+faststart',str(pending)]
    with Popen(args, stdin=PIPE) as encoder:
        for frame in range(duration*fps):
            t = tau*frame/(duration*fps)
            # A continuous map shared by adjacent mesh cells keeps folds joined at every boundary.
            def sample(x,y):
                u,v = x/w,y/h
                return (w*(.105+.79*u+.072*sin(t+4.8*v+1.15*sin(4*u-t))+.022*cos(t-5*u+3*v)),
                        h*(.11+.78*v+.077*cos(t-4.2*u+.95*sin(t+3*v))+.023*sin(2*t+4*v-2*u)))
            points = [[sample(x,y) for x in xs] for y in ys]
            mesh = [((xs[i],ys[j],xs[i+1],ys[j+1]),
                     (*points[j][i],*points[j+1][i],*points[j+1][i+1],*points[j][i+1]))
                    for j in range(rows) for i in range(cols)]
            image = plate.transform((w,h),Image.Transform.MESH,mesh,Image.Resampling.BILINEAR)
            if frame == 0:
                image.save(poster,'WEBP',quality=93)
            encoder.stdin.write(image.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Could not encode the team background')
    pending.replace(movie)
    return poster, movie
