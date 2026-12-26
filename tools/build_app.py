"""Build the desktop app for this computer's system, ready to use without Python."""

import argparse
from importlib.metadata import version
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

EXECUTABLE_NAME = 'KA_Photo_Extractor'
APP_NAME = 'Kinect Adventures Photo Extractor.app'
PACKAGE_NAME = 'ka-photo-extractor'
DESKTOP_ENTRY = f'''[Desktop Entry]
Type=Application
Name=Kinect Adventures Photo Extractor
Comment=Recover photos from Kinect Adventures! save files
Exec={PACKAGE_NAME}
Icon={PACKAGE_NAME}
Categories=Graphics;Photography;
StartupWMClass={PACKAGE_NAME}
'''
# Linux packages: the app uses GTK from the system and needs the C library of Ubuntu 24.04 or newer.
DEBIAN_CONTROL = f'''Package: {PACKAGE_NAME}
Version: {{release}}
Architecture: amd64
Maintainer: NightMean <5726996+NightMean@users.noreply.github.com>
Installed-Size: {{size}}
Depends: libc6 (>= 2.39), libgtk-3-0t64 | libgtk-3-0
Section: graphics
Priority: optional
Homepage: https://github.com/NightMean/Kinect-Adventures-Photo-Extractor
Description: Recover photos from Kinect Adventures! save files
 Finds the photos inside exported Xbox 360 save files and extracts them as
 ordinary JPG files.
'''
# Library names instead of package names, because Fedora and openSUSE name the packages differently.
# rpmbuild must not strip the program: that removes the Python code stored at its end.
RPM_SPEC = f'''%global __os_install_post %{{{{nil}}}}
%global debug_package %{{{{nil}}}}
%global _build_id_links none
%global _binary_payload w6.xzdio
Name: {PACKAGE_NAME}
Version: {{release}}
Release: 1
Summary: Recover photos from Kinect Adventures! save files
License: MIT
URL: https://github.com/NightMean/Kinect-Adventures-Photo-Extractor
AutoReqProv: no
Requires: libc.so.6(GLIBC_2.39)(64bit), libgtk-3.so.0()(64bit)

%description
Finds the photos inside exported Xbox 360 save files and extracts them as
ordinary JPG files.

%install
mkdir -p "%{{{{buildroot}}}}"
cp -a "{{tree}}/." "%{{{{buildroot}}}}/"

%files
/usr/bin/{PACKAGE_NAME}
/usr/lib/{PACKAGE_NAME}
/usr/share/applications/{PACKAGE_NAME}.desktop
/usr/share/icons/hicolor/scalable/apps/{PACKAGE_NAME}.svg
/usr/share/doc/{PACKAGE_NAME}
'''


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


def package(built: Path, destination: Path, root: Path, release: str) -> list[Path]:
    """Turn the program into its download files. Every name contains the version."""
    destination.mkdir(parents=True, exist_ok=True)
    name = f'{EXECUTABLE_NAME}_{release}'
    if sys.platform == 'win32':
        target = destination / f'{name}_Windows.exe'
        os.replace(built / f'{EXECUTABLE_NAME}.exe', target)
        return [target]
    if sys.platform == 'darwin':
        processor = 'Apple' if platform.machine() == 'arm64' else 'Intel'
        return [disk_image(built / APP_NAME, destination / f'{name}_macOS_{processor}.dmg')]
    archive = destination / f'{name}_Linux.tar.gz'
    with tarfile.open(archive, 'w:gz') as output:
        output.add(built / EXECUTABLE_NAME, EXECUTABLE_NAME,
                   filter=lambda item: item.replace(uid=0, gid=0, uname='', gname='', deep=False))
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder) / 'tree'
        installed_files(tree, built / EXECUTABLE_NAME, root)
        return [debian_package(tree, destination / f'{name}_Linux.deb', release),
                rpm_package(tree, destination / f'{name}_Linux.rpm', release), archive]


def disk_image(app: Path, target: Path) -> Path:
    """Put the macOS app beside a link to Applications, so that users can drag it there."""
    with tempfile.TemporaryDirectory() as folder:
        # ditto keeps the links and the signature inside the app.
        subprocess.run(['ditto', str(app), str(Path(folder) / app.name)], check=True, timeout=120)
        (Path(folder) / 'Applications').symlink_to('/Applications')
        subprocess.run(['hdiutil', 'create', '-quiet', '-ov', '-format', 'UDZO', '-fs', 'HFS+',
                        '-volname', app.stem, '-srcfolder', folder, str(target)], check=True, timeout=300)
    return target


def installed_files(tree: Path, program: Path, root: Path) -> None:
    """Lay out the program, its command, icon, and menu entry as they are installed on Linux."""
    files = {
        f'usr/lib/{PACKAGE_NAME}/{EXECUTABLE_NAME}': program,
        f'usr/share/icons/hicolor/scalable/apps/{PACKAGE_NAME}.svg':
            root / 'src' / 'kinect_photos' / 'assets' / 'app.svg',
        f'usr/share/doc/{PACKAGE_NAME}/copyright': root / 'LICENSE',
    }
    for path, source in files.items():
        (tree / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, tree / path)
    entry = tree / 'usr' / 'share' / 'applications' / f'{PACKAGE_NAME}.desktop'
    entry.parent.mkdir()
    entry.write_text(DESKTOP_ENTRY, encoding='utf-8')
    command = tree / 'usr' / 'bin' / PACKAGE_NAME
    command.parent.mkdir()
    command.symlink_to(f'../lib/{PACKAGE_NAME}/{EXECUTABLE_NAME}')
    for path in (tree, *tree.rglob('*')):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() or path.name == EXECUTABLE_NAME else 0o644)


def debian_package(tree: Path, target: Path, release: str) -> Path:
    """Build the installer for Ubuntu and Debian."""
    with tempfile.TemporaryDirectory() as folder:
        package_tree = Path(folder) / 'package'
        shutil.copytree(tree, package_tree, symlinks=True)
        size = sum(path.stat().st_size for path in tree.rglob('*') if path.is_file() and not path.is_symlink())
        control = package_tree / 'DEBIAN' / 'control'
        control.parent.mkdir()
        control.write_text(DEBIAN_CONTROL.format(release=release, size=size // 1024), encoding='utf-8')
        subprocess.run(['dpkg-deb', '--build', '--root-owner-group', '-Zxz', str(package_tree), str(target)],
                       check=True, timeout=300, stdout=subprocess.DEVNULL)
    return target


def rpm_package(tree: Path, target: Path, release: str) -> Path:
    """Build the installer for Fedora and openSUSE."""
    with tempfile.TemporaryDirectory() as folder:
        spec = Path(folder) / f'{PACKAGE_NAME}.spec'
        spec.write_text(RPM_SPEC.format(release=release, tree=tree), encoding='utf-8')
        subprocess.run(['rpmbuild', '-bb', '--quiet', '--target', 'x86_64', '--define', f'_topdir {folder}/rpm',
                        '--define', f'_rpmdir {folder}/out', str(spec)],
                       check=True, timeout=300, stdout=subprocess.DEVNULL)
        built, = Path(folder, 'out').rglob('*.rpm')
        shutil.move(built, target)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    release = version('kinect-adventures-photo-extractor')
    parser.add_argument('-V', '--version', action='version', version=release)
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
        targets = package(built, root / 'dist' / 'desktop', root, release)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f'Cannot write the download file. Close the app and retry. {exc}', file=sys.stderr)
        return 1
    for target in targets:
        print(f'Built {target}')
    print(f'Build log: {log}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
