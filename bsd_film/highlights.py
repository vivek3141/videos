"""Cut a one-minute sample and the full gallery shot from the HD film renders."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


# Sequence, paragraph, first pose, number of HD frames. A negative first
# pose counts from the end of its paragraph, to retain the final fade.
SHOTS = (
    ('opening', 0, 0, 501),           # Follow the brass scale to both papers.
    ('curves', 1, .126, 90),          # Compass
    ('curves', 10, 0, 345),            # Walk through the frame and into the graph.
    ('chord', 6, .35, 135),           # Tangent under the lens
    ('grid', 8, .665, 140),           # Independent directions
    ('residues', 2, .725, 137),       # Two steps of three
    ('analysis_plot', 5, .424, 147),  # Overlapping disks
    ('proof', 0, .715, 155),          # Height at a crossing
    ('proof', 3, -150, 150),          # Return to the frame
)


def ffmpeg(*args):
    subprocess.run(['ffmpeg', '-y', '-nostdin', '-v', 'error', *args], check=True)


def excerpt(src, start, frames, dest, fade_in=False, fade_out=False):
    filters = ['fps=30']
    if fade_in:
        filters.append('fade=in:0:5')
    if fade_out:
        filters.append(f'fade=out:{frames-6}:5')
    ffmpeg('-ss', f'{start/30:.9f}', '-threads', '1', '-i', src,
           '-map', '0:v:0', '-frames:v', str(frames), '-vf', ','.join(filters),
           '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-threads', '2',
           '-bf', '0', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dest)
    count = int(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=nb_frames', '-of', 'csv=p=0', dest], text=True))
    if count != frames:
        raise ValueError(f'{src} ended after {count} of {frames} requested frames')


def build(movies, out, timing):
    out.mkdir(parents=True, exist_ok=True)
    gallery = timing['curves']
    excerpt(movies/'curves.mp4', sum(gallery[:-1]), gallery[-1], out/'BSD-Gallery.mp4')
    if sum(n for _, _, _, n in SHOTS) != 60*30:
        raise ValueError('Check the length of the montage')
    with TemporaryDirectory() as folder:
        base = Path(folder)
        cuts = []
        for i, (seq, beat, pose, n) in enumerate(SHOTS):
            durations = timing[seq]
            length = durations[beat]
            start = round((length-1)*pose) if pose >= 0 else length+pose
            if not 0 <= start <= length-n:
                raise ValueError(f'Check the trim for {seq} paragraph {beat}')
            dest = base/f'{i}.mp4'
            excerpt(movies/f'{seq}.mp4', sum(durations[:beat])+start, n,
                    dest, i != 0, i != len(SHOTS)-1)
            cuts.append(f'file {dest.name}\nduration {n/30:.10f}\n')
        listing = base/'join.ffconcat'
        listing.write_text(''.join(cuts))
        ffmpeg('-f', 'concat', '-i', listing, '-map', '0:v', '-c', 'copy',
               '-movflags', '+faststart', out/'BSD-Highlights.mp4')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('movies', type=Path)
    cli.add_argument('out', type=Path)
    args = cli.parse_args()
    build(args.movies, args.out, json.loads(Path(__file__).with_name('timing.json').read_text()))
