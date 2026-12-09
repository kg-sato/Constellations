"""Cut a gameplay trailer from Studio video_capture clips with ffmpeg (tech spec M4 "trailer").
    python tools/make_trailer.py <out.mp4> <clip.mp4>@<start>-<end>[@<caption>][@audio=<clip2.mp4>:<start2>] <still.png>@0-<seconds>[@<caption>] ...
Each segment is trimmed, scaled to 1920x1080 at 30 fps, captioned (optional, bottom centre) and joined with 0.4 s
crossfades; a .png segment becomes a slow push-in (zoompan). Audio is dropped, unless TRAILER_AUDIO=1: then the clips'
own game audio is kept and crossfaded with the picture (clips only, no .png segments); a segment's audio=<clip2>:<start2>
takes its sound from another clip instead (for a picture that falls in a music rest), and the last second fades out."""
import os, pathlib, subprocess, sys

FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
FADE = 0.4
CAP_SECS = os.environ.get("TRAILER_CAPTION_SECS")  # show each caption only for its segment's first N seconds
AUDIO = os.environ.get("TRAILER_AUDIO") == "1"


def main():
    out = sys.argv[1]
    segs = []
    for arg in sys.argv[2:]:
        parts = arg.split("@")
        a, b = (float(x) for x in parts[1].split("-"))
        extra = [x for x in parts[2:] if x.startswith("audio=")]
        caps = [x for x in parts[2:] if not x.startswith("audio=")]
        src = extra[0][6:].rsplit(":", 1) if extra else None
        segs.append((parts[0], a, b, caps[0] if caps else "", (src[0], float(src[1])) if src else None))
    assert segs, "no segments"
    assert not (AUDIO and any(p.lower().endswith(".png") for p, *_ in segs)), "TRAILER_AUDIO needs clip segments only"
    cmd = [FFMPEG, "-y", "-loglevel", "error"]
    for path, a, b, *_ in segs:
        if path.lower().endswith(".png"):
            cmd += ["-loop", "1", "-framerate", "30", "-t", str(b - a), "-i", path]
        else:
            cmd += ["-ss", str(a), "-t", str(b - a), "-i", path]
    chains, offset = [], 0.0
    for i, (path, a, b, cap, _) in enumerate(segs):
        f = f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1"
        if path.lower().endswith(".png"):  # slow push-in, 8 % over the segment
            frames = int((b - a) * 30)
            f += f",zoompan=z='1+0.08*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30"
        f += ",format=yuv420p"
        if cap:
            text = cap.replace("'", "").replace(":", "\\:")
            f += (f",drawtext=fontfile='{FONT}':text='{text}':fontsize=64:fontcolor=white:borderw=6:bordercolor=black"
                  f":x=(w-text_w)/2:y=h-150" + (f":enable='lt(t,{CAP_SECS})'" if CAP_SECS else ""))
        chains.append(f + f"[v{i}]")
    last = "v0"
    offset = segs[0][2] - segs[0][1]
    for i in range(1, len(segs)):
        offset -= FADE
        chains.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={offset:.3f}[x{i}]")
        last = f"x{i}"
        offset += segs[i][2] - segs[i][1]
    audio = ["-an"]
    if AUDIO:  # acrossfade overlaps by the same FADE as xfade, so sound and picture stay in step
        alast, extra_in = "a0", len(segs)
        for i, (_, a, b, _, src) in enumerate(segs):
            if src:  # same length as the picture, so the crossfades stay in step
                cmd += ["-ss", str(src[1]), "-t", str(b - a), "-i", src[0]]
                chains.append(f"[{extra_in}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
                extra_in += 1
            else:
                chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
        for i in range(1, len(segs)):
            chains.append(f"[{alast}][a{i}]acrossfade=d={FADE}[ax{i}]")
            alast = f"ax{i}"
        chains.append(f"[{alast}]afade=t=out:st={max(0.0, offset - 1.0):.3f}:d=1.0[aout]")
        audio = ["-map", "[aout]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-filter_complex", ";".join(chains), "-map", f"[{last}]", *audio, "-c:v", "libx264", "-crf", "20", "-preset", "medium", out]
    subprocess.run(cmd, check=True)
    print("TRAILER", out, f"{offset:.1f}s", pathlib.Path(out).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
