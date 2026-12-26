# PyInstaller build: version and package resources come from the installed project.
from importlib.metadata import version
import json
from pathlib import Path
import re
import subprocess
import sys
from PyInstaller.utils.hooks import collect_data_files, copy_metadata

NAME = 'KA_Photo_Extractor'
TITLE = 'Kinect Adventures Photo Extractor'
ICON = str(Path(SPECPATH) / 'src' / 'kinect_photos' / 'assets' / 'app.ico')
release = version('kinect-adventures-photo-extractor')
commit = subprocess.run(['git', 'rev-parse', '--short=12', 'HEAD'], cwd=SPECPATH,
                        check=True, capture_output=True, text=True, timeout=10).stdout.strip()
dirty = bool(subprocess.run(['git', 'status', '--porcelain'], cwd=SPECPATH,
                            check=True, capture_output=True, text=True, timeout=10).stdout.strip())
build_info = Path(SPECPATH) / 'build' / 'build-info.json'
build_info.parent.mkdir(exist_ok=True)
build_info.write_text(json.dumps({'commit': commit, 'dirty': dirty}), encoding='utf-8')


def windows_identity():
    from PyInstaller.utils.win32.versioninfo import (
        FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo,
    )
    numbers = tuple(int(part) for part in release.split('.')) + (0,)
    return VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers, mask=0x3f, flags=0,
                          OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
        kids=[StringFileInfo([StringTable('040904B0', [
            StringStruct('FileVersion', release), StringStruct('ProductVersion', release),
            StringStruct('ProductName', TITLE),
            StringStruct('FileDescription', 'Recover Kinect Adventures photos'),
            StringStruct('Comments', commit + ('-dirty' if dirty else '')),
        ])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])],
    )


def gtk_libraries():
    """Name GTK and all that it needs. Every Linux desktop has these, matched to its themes."""
    linker = subprocess.run(['/sbin/ldconfig', '-p'], check=True, capture_output=True, text=True, timeout=10).stdout
    gtk = re.search(r'libgtk-3\.so\.0 .*=> (\S+)', linker).group(1)
    needed = subprocess.run(['ldd', gtk], check=True, capture_output=True, text=True, timeout=10).stdout
    names = {'libgtk-3.so.0', *re.findall(r'^\s*(\S+) =>', needed, re.MULTILINE)}
    return names - {'libbsd.so.0', 'libmd.so.0'}  # Other distributions build GTK without these.


resources = collect_data_files('kinect_photos')
resources += copy_metadata('kinect-adventures-photo-extractor')
resources += copy_metadata('wxPython', recursive=True) + copy_metadata('Pillow', recursive=True)
resources += [(str(Path(SPECPATH) / 'LICENSE'), 'licenses/project')]
resources += [(str(build_info), 'kinect_photos')]
analysis = Analysis(['KinectPhotos.pyw'], datas=resources, hiddenimports=[],
                    hookspath=[], excludes=['numpy'], noarchive=False)
archive = PYZ(analysis.pure)
if sys.platform == 'darwin':
    exe = EXE(archive, analysis.scripts, exclude_binaries=True, name=NAME, upx=False, console=False)
    files = COLLECT(exe, analysis.binaries, analysis.datas, name=NAME, upx=False)
    BUNDLE(files, name=f'{TITLE}.app', icon=ICON, version=release,
           bundle_identifier='io.github.nightmean.kinect-adventures-photo-extractor')
else:
    options = {}
    if sys.platform == 'win32':
        options = {'hide_console': 'hide-early', 'version': windows_identity(), 'icon': ICON}
    else:
        system = gtk_libraries()
        analysis.binaries = [item for item in analysis.binaries if Path(item[0]).name not in system]
    exe = EXE(archive, analysis.scripts, analysis.binaries, analysis.datas, [],
              name=NAME, debug=False, strip=False, upx=False, console=True, **options)
