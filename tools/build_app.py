"""Build the desktop app for this computer's system, ready to use without Python."""

import argparse
from importlib.metadata import version
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile

EXECUTABLE_NAME = 'KA_Photo_Extractor'
APP_NAME = 'Kinect Adventures Photo Extractor.app'


def build_icon(root: Path) -> None:
    """Render the maintained vector into the app's multi-resolution Windows icon."""
    import wx
    import wx.svg
    from PIL import Image

    app = wx.App.Get() or wx.App(False)
    assets = root / 'src' / 'kinect_photos' / 'assets'
    vector = wx.svg.SVGimage.CreateFromFile(str(assets / 'app.svg'))
    pixels = vector.ConvertToBitmap(width=256, height=256).ConvertToImage()
    image = Image.frombytes('RGB', (256, 256), bytes(pixels.GetData()))
    image.putalpha(Image.frombytes('L', (256, 256), bytes(pixels.GetAlpha())))
    image.save(assets / 'app.ico', sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])


def package(built: Path, destination: Path) -> Path:
    """Move the program to its download file. Archives keep it executable on Linux and macOS."""
    destination.mkdir(parents=True, exist_ok=True)
    if sys.platform == 'win32':
        target = destination / f'{EXECUTABLE_NAME}.exe'
        os.replace(built / target.name, target)
    elif sys.platform == 'darwin':
        processor = 'Apple' if platform.machine() == 'arm64' else 'Intel'
        target = destination / f'{EXECUTABLE_NAME}_macOS_{processor}.zip'
        target.unlink(missing_ok=True)
        subprocess.run(['ditto', '-c', '-k', '--keepParent', str(built / APP_NAME), str(target)],
                       check=True, timeout=120)
    else:
        target = destination / f'{EXECUTABLE_NAME}_Linux.tar.gz'
        with tarfile.open(target, 'w:gz') as archive:
            archive.add(built / EXECUTABLE_NAME, EXECUTABLE_NAME,
                        filter=lambda item: item.replace(uid=0, gid=0, uname='', gname='', deep=False))
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-V', '--version', action='version',
                        version=version('kinect-adventures-photo-extractor'))
    parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    if sys.platform == 'win32':
        build_icon(root)
    logs = root / 'build'
    logs.mkdir(exist_ok=True)
    log = logs / 'app-build.log'
    built = root / 'build' / 'app-dist'
    command = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--distpath', str(built),
               '--workpath', str(root / 'build' / 'pyinstaller'), str(root / 'KinectPhotos.spec')]
    try:
        with log.open('w', encoding='utf-8') as output:
            result = subprocess.run(command, cwd=root, stdout=output, stderr=subprocess.STDOUT,
                                    timeout=600, check=False)
    except subprocess.TimeoutExpired:
        print(f'Build exceeded 10 minutes. Log: {log}', file=sys.stderr)
        return 1
    if result.returncode:
        print(f'Build failed ({result.returncode}). Log: {log}', file=sys.stderr)
        return result.returncode
    try:
        target = package(built, root / 'dist' / 'desktop')
    except (OSError, subprocess.SubprocessError) as exc:
        print(f'Cannot write the download file. Close the app and retry. {exc}', file=sys.stderr)
        return 1
    print(f'Built {target}')
    print(f'Build log: {log}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
