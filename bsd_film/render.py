"""Render a film section at its narration pace from the timing map."""
from fractions import Fraction
import ctypes
import ctypes.util
import sys
import importlib
from time import monotonic

import av
import cairocffi as cairo
from ink import ease, paint, BLACK


def _converter():
    """Use libyuv when installed, with a portable FFmpeg fallback."""
    library = ctypes.util.find_library("yuv") if sys.byteorder == "little" else None
    if library is None:
        v = av.video.reformatter.VideoReformatter()
        return lambda frame: v.reformat(frame, format='yuv420p', threads=1)
    to_i420 = ctypes.CDLL(library).ARGBToI420
    to_i420.argtypes = [ctypes.c_void_p, ctypes.c_int]*4 + [ctypes.c_int]*2

    def convert(frame):
        yuv = av.VideoFrame(frame.width, frame.height, 'yuv420p')
        args = [i for plane in (frame.planes[0], *yuv.planes)
                for i in (plane.buffer_ptr, plane.line_size)]
        if to_i420(*args, frame.width, frame.height):
            raise ValueError('RGB to YUV conversion failed')
        return yuv
    return convert


def render(name, durations, out, width=1920, fps=30, step=1):
    draw = importlib.import_module(name).draw
    start = monotonic()
    out.mkdir(exist_ok=True, parents=True)
    dest = out/(name+'.mp4')
    movie = av.open(str(dest.with_suffix('.tmp.mp4')), mode='w')
    stream = movie.add_stream('libx264',rate=fps)
    stream.cctx.width,stream.cctx.height = width,width*9//16
    stream.cctx.pix_fmt = 'yuv420p'
    stream.cctx.options = {'crf':'14','preset':'ultrafast','threads':'1',
                      'x264-params':'keyint=120:scenecut=0:bframes=0'}
    clock = 0
    pending = {}
    convert = _converter()
    frame = av.VideoFrame(width,stream.cctx.height,'bgra')
    plane = frame.planes[0]
    surface = cairo.ImageSurface.create_for_data(
        memoryview(plane),cairo.FORMAT_RGB24,width,stream.cctx.height,plane.line_size)
    for i,total in enumerate(durations):
        for j in range(0,total,step):
            c = cairo.Context(surface)
            c.set_operator(cairo.OPERATOR_SOURCE)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.scale(width/1920,width/1920)
            c.set_source_rgb(0,0,0)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
            draw(c,i,j/(total-1))
            if i == 0 or i == len(durations)-1:
                fade = 1-ease(min(j if i==0 else total,total-1-j if i==len(durations)-1 else total),0,12)
                if fade>0:
                    paint(c,BLACK,fade)
                    c.paint()
            surface.flush()
            video = convert(frame)
            video.pts = clock
            video.time_base = Fraction(1,fps)
            video.duration = min(step,total-j)
            pending[clock] = video.duration
            for pkt in stream.encode(video):
                pkt.duration = pending.pop(pkt.pts)
                movie.mux(pkt)
            clock += min(step,total-j)
        print(f'{name} {i}  {clock} ticks  {clock/(monotonic()-start):.1f} ticks/s',flush=True)
    for pkt in stream.encode():
        pkt.duration = pending.pop(pkt.pts)
        movie.mux(pkt)
    assert not pending
    movie.close()
    dest.with_suffix('.tmp.mp4').replace(dest)
