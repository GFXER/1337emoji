"""Build the release zips: release/1337emoji-mac.zip and release/1337emoji-win.zip.
Run build_cep.py first. ffmpeg binaries are not in git; point at them with env vars:
  FFMPEG_MAC=/path/to/ffmpeg (static arm64)  FFMPEG_WIN=/path/to/ffmpeg.exe (static win64 GPL)
python3 make_release.py"""
import os, shutil, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.join(HERE, 'build', 'com.cheats1337.emoji')
OUT = os.path.join(HERE, 'release')
VERSION = '2.2'

README = {
    'mac': '''1337emoji {v} - emoji transitions for Premiere Pro + After Effects (macOS)

1. Double-click "Install 1337emoji.command"
   (if macOS blocks it: right-click it -> Open -> Open)
2. Restart Premiere Pro / After Effects
3. Window -> Extensions -> 1337emoji

Apple Silicon Macs: ffmpeg is included. Intel Macs: also run  brew install ffmpeg
Full guide: https://github.com/GFXER/1337emoji
''',
    'win': '''1337emoji {v} - emoji transitions for Premiere Pro + After Effects (Windows 10/11)

1. Unzip this folder first (right-click the zip -> Extract All). Don't run it from inside the zip.
2. Double-click "Install 1337emoji.bat"
   (if Windows SmartScreen warns: More info -> Run anyway)
3. Restart Premiere Pro / After Effects
4. Window -> Extensions -> 1337emoji

ffmpeg is included. Renders go to your Videos\\1337emoji folder.
Full guide: https://github.com/GFXER/1337emoji
''',
}
LICENSE = {
    'mac': 'bin/ffmpeg is an unmodified static build of FFmpeg 7.1 (arm64), licensed under the GNU GPL v2+.\n',
    'win': 'bin/ffmpeg.exe is an unmodified static build of FFmpeg 8.1 (win64, BtbN/FFmpeg-Builds), licensed under the GNU GPL v3.\n',
}
LICENSE_TAIL = ('FFmpeg source code: https://ffmpeg.org/download.html  ·  License: https://www.gnu.org/licenses/\n'
                '1337emoji only runs it as a separate program to encode ProRes 4444 clips.\n')


def build(plat, ffmpeg):
    if not ffmpeg or not os.path.isfile(ffmpeg):
        sys.exit(f'{plat}: ffmpeg binary not found ({ffmpeg!r}); set FFMPEG_{plat.upper()}')
    stage = os.path.join(HERE, 'build', f'_stage_{plat}', '1337emoji')
    shutil.rmtree(os.path.dirname(stage), ignore_errors=True)
    shutil.copytree(PANEL, os.path.join(stage, 'com.cheats1337.emoji'), ignore=shutil.ignore_patterns('.debug', '.DS_Store'))
    bin_dir = os.path.join(stage, 'com.cheats1337.emoji', 'bin')
    os.makedirs(bin_dir)
    exe = 'ffmpeg.exe' if plat == 'win' else 'ffmpeg'
    shutil.copyfile(ffmpeg, os.path.join(bin_dir, exe))
    os.chmod(os.path.join(bin_dir, exe), 0o755)
    nl = '\r\n' if plat == 'win' else '\n'
    full_lic = os.path.join(os.path.dirname(ffmpeg), 'LICENSE.txt')   # full GPL text shipped with the build, if present
    if os.path.isfile(full_lic):
        shutil.copyfile(full_lic, os.path.join(bin_dir, 'FFMPEG_COPYING.txt'))
    with open(os.path.join(bin_dir, 'FFMPEG_LICENSE.txt'), 'w', newline=nl) as f:
        f.write(LICENSE[plat] + LICENSE_TAIL)
    with open(os.path.join(stage, 'READ_ME_FIRST.txt'), 'w', newline=nl) as f:
        f.write(README[plat].format(v=VERSION))
    inst = 'Install 1337emoji.bat' if plat == 'win' else 'Install 1337emoji.command'
    shutil.copyfile(os.path.join(HERE, 'installer', inst), os.path.join(stage, inst))
    os.chmod(os.path.join(stage, inst), 0o755)

    os.makedirs(OUT, exist_ok=True)
    zpath = os.path.join(OUT, f'1337emoji-{plat}.zip')
    root = os.path.dirname(stage)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d, dirs, files in os.walk(root):
            dirs.sort()
            rel = os.path.relpath(d, root)
            if rel != '.':
                z.write(d, rel + '/')
            for fn in sorted(files):
                full = os.path.join(d, fn)
                info = zipfile.ZipInfo.from_file(full, os.path.relpath(full, root))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (os.stat(full).st_mode & 0xFFFF) << 16   # keep +x for the mac installer/ffmpeg
                with open(full, 'rb') as fh:
                    z.writestr(info, fh.read(), compresslevel=9)
    shutil.rmtree(root)
    print(f'{zpath}  {os.path.getsize(zpath) / 1e6:.1f} MB')


if __name__ == '__main__':
    if not os.path.isdir(PANEL):
        sys.exit('run build_cep.py first')
    for plat in (sys.argv[1:] or ['mac', 'win']):
        build(plat, os.environ.get(f'FFMPEG_{plat.upper()}'))
