# Public V10 project. Run from the repository root.
default:
    @just --list

# Check the published materials offline using only the Python standard library.
check:
    python3 -B brant/v8/subtitles/build.py --check --timeline v10/timeline.csv
    python3 -B brant/v10/subtitles/build.py --check
    python3 -B v10/check.py

# Render the 195-frame title sequence with Pillow, NumPy, SciPy and FFmpeg.
titles:
    python3 -B v2-rough-cut/v8/letterpress.py

# Render the 240-frame opening of the tools chapter, without a V9 base movie.
tools:
    npm ci --prefix v3-swarm/v3/swarm --ignore-scripts --no-audit --no-fund
    bash v3-swarm/v3/swarm/v10/build.sh head

# Verify the private production inputs before a full rebuild.
assets:
    sha256sum --check --quiet v10/local-inputs.sha256

# Rebuild both V10 cuts from the locked V9 B base and local chapter deliveries.
build: check assets
    python3 -B v2-rough-cut/v10/remix.py
    python3 -B v2-rough-cut/v10/bus10.py
    python3 -B v2-rough-cut/v10/assemble10.py tools news words questions human
    python3 -B v2-rough-cut/v10/assemble10.py captions brant/v10/subtitles/film.srt
    python3 -B v2-rough-cut/v10/assemble10.py build
    python3 -B v2-rough-cut/v10/audit10.py
    python3 -B v10/check.py --master v2-rough-cut/v10/out/人生如梦-V10-1080p.mp4
