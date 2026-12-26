<div align="center">
  <img src="src/kinect_photos/assets/app.svg" alt="Kinect Adventures Photo Extractor icon" width="112" />

  <h1>Kinect Adventures Photo Extractor</h1>

  <div>
    <a href="https://github.com/NightMean/kinect-adventures-photo-extractor/releases/latest"><img src="https://img.shields.io/github/v/release/NightMean/kinect-adventures-photo-extractor?style=flat" alt="GitHub Release" /></a>
    <a href="https://github.com/NightMean/kinect-adventures-photo-extractor/releases"><img src="https://img.shields.io/github/downloads/NightMean/kinect-adventures-photo-extractor/total?style=flat" alt="Downloads" /></a>
    <a href="#how-to-use"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blue?style=flat" alt="Platforms: Windows, Linux and macOS" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/NightMean/kinect-adventures-photo-extractor?style=flat" alt="License" /></a>
  </div>

  <p>
    <a href="#features">Features</a> ·
    <a href="#screenshots">Screenshots</a> ·
    <a href="#how-to-use">Download</a> ·
    <a href="#copy-files-from-your-xbox-360">Copy files from your Xbox</a> ·
    <a href="#limitations">Limitations</a> ·
    <a href="#contributing">Contributing</a>
  </p>
</div>

## What it is

Recover photos embedded in Xbox 360 **Kinect Adventures!** save files. Scan an
exported Xbox folder and extract selected images as ordinary JPG files.

## Features

- Automatically searches the selected folder and its subfolders for Kinect
  Adventures photo saves.
- The app embeds a valid date from a `PM9_*` filename into JPEG EXIF by default,
  without recompressing the image. Uncheck **Embed photo date** to preserve the original
  JPEG bytes.
- Keeps existing photos and source files unchanged; identical exports are
  skipped on reruns.

## Screenshots

![Kinect Adventures Photo Extractor window](assets/screenshots/Screenshot.png)

## How to use

### Windows app

Download the file that ends with `Windows.exe` from the
[latest release](https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/releases/latest) and open it.

1. Click **Open Kinect Adventures files…** and choose the main folder containing
   your exported Xbox files. The app searches subfolders automatically.
2. Choose an **Export folder** on your PC.
3. Review the discovered photos, preview them, and check the ones you want.
4. Click **Extract selected**. Progress and the saved, existing, and failed
   counts appear in the window.

> [!NOTE]
> The app writes a `recovery-report.json` beside the exported photos. It
> contains relative source filenames and recovery results.

### Linux app

The app needs a 64-bit Intel or AMD PC with Ubuntu 24.04, Debian 13, a current
Fedora, openSUSE Tumbleweed, or a similar newer system. Download the file for your
system from the [latest release](https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/releases/latest).

**Ubuntu, Debian, and similar systems:** download the file that ends with `Linux.deb` and
install it from the folder with the download:

```sh
sudo apt install ./KA_Photo_Extractor_*_Linux.deb
```

**Fedora:** download the file that ends with `Linux.rpm` and install it:

```sh
sudo dnf install ./KA_Photo_Extractor_*_Linux.rpm
```

**openSUSE:** download the same file. The package is not signed, so the command allows that:

```sh
sudo zypper install --allow-unsigned-rpm ./KA_Photo_Extractor_*_Linux.rpm
```

**Other systems, or without installing:** download the file that ends with `Linux.tar.gz`.
It needs GTK 3, which most desktops already have:

```sh
tar -xzf KA_Photo_Extractor_*_Linux.tar.gz
./KA_Photo_Extractor
```

After an installation, open **Kinect Adventures Photo Extractor** from the applications
menu. Then follow the same steps as in the Windows app. The package is called
`ka-photo-extractor` when you want to remove it.

### macOS app

Download the file for your Mac from the
[latest release](https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/releases/latest).
**Apple menu → About This Mac** shows which chip or processor it has.

- Apple chip: the file that ends with `macOS_Apple.dmg`
- Intel processor: the file that ends with `macOS_Intel.dmg`

Open the file and drag the app to **Applications**. The app is not registered with
Apple, so macOS blocks it the first time:

- **macOS 15 or newer:** open the app and close the message. Then go to **System
  Settings → Privacy & Security** and click **Open Anyway**.
- **macOS 14 or older:** right-click the app, choose **Open**, and click **Open** again.

Then follow the same steps as in the Windows app.

### Install with Python instead

This also works on Linux and macOS when the downloads do not suit your system. It
requires Python 3.11 or newer. On Ubuntu, install these packages first:

```sh
sudo apt install python3-venv libgtk-3-0 libsdl2-2.0-0 libnotify4 libcurl4 libxtst6 libsm6
```

Install the app and start it:

```sh
python3 -m venv ~/kinect-photos
~/kinect-photos/bin/pip install "kinect-adventures-photo-extractor[gui] @ https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/archive/refs/heads/main.zip"
~/kinect-photos/bin/kinect-photos-gui
```

To update the app later:

```sh
~/kinect-photos/bin/pip install --force-reinstall --no-deps "kinect-adventures-photo-extractor[gui] @ https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/archive/refs/heads/main.zip"
```

### Python CLI (Linux or terminal)

Requires Python 3.10+. The Python installation above already includes the CLI. To
install only the CLI on Linux or macOS (Ubuntu needs `sudo apt install python3-venv` first):

```sh
python3 -m venv ~/kinect-photos
~/kinect-photos/bin/pip install "kinect-adventures-photo-extractor @ https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/archive/refs/heads/main.zip"
```

On Windows:

```powershell
python -m pip install "kinect-adventures-photo-extractor @ https://github.com/NightMean/Kinect-Adventures-Photo-Extractor/archive/refs/heads/main.zip"
```

The CLI extracts the original photos into a ZIP archive, without adding dates to
them. On Windows, the command is just `kinect-photos`.

```sh
~/kinect-photos/bin/kinect-photos "/path/to/Content" --recursive --output photos.zip
```

<details>
<summary>CLI arguments and options (<code>--help</code>)</summary>

| Argument | Description |
| --- | --- |
| `inputs` | One or more exported photo files or directories. Directories are scanned when `--recursive` is set. |
| `-o`, `--output ZIP` | Required destination ZIP. Existing files are never overwritten. |
| `-r`, `--recursive` | Find Kinect Adventures photo files in input directories and their subdirectories. |
| `-V`, `--version` | Show the program version and exit. |
| `-h`, `--help` | Show command-line help and exit. |

</details>

---

### Copy files from your Xbox 360

These steps are also available in the app under **Help → Export guide**.

1. In Xbox 360 **Storage/Memory** settings, open the device containing your
   **Kinect Adventures!** photo saves and copy them to a USB drive. If the saves
   are already on a USB drive, use that drive.
2. Choose the option that matches the USB drive's format:

   - **Option 1 — newer external USB format:** Xbox's April 2015 system update added
     external USB storage support up to 2 TB. For a drive using this newer
     format, connect it to a PC and copy its `Content` folder in File Explorer.
     If Windows does not show the files, use Option 2.
     See [Xbox Wire's 2015 update](https://news.xbox.com/en-us/2015/04/30/xbox-360-system-update-now-available-adds-support-for-2tb-hard-drives/)
     and [FATXplorer's format notes](https://fatxplorer.eaton-works.com/2015/06/09/2-5-4-now-available/).
   - **Option 2 — legacy FATX/XTAF format:** If File Explorer cannot show the individual
     saves, use a storage browser such as [USB XTAF Explorer](https://gruntmods.com/usb-xtaf-explorer/)
     to copy the Kinect Adventures files or the `Content` folder. This is a
     discontinued utility. The drive's format, not the age of the photos,
     determines whether this step is needed. Do not format the drive to extract
     photos.

3. Copy the entire `Content` folder to your PC. The app automatically searches
   it and its subfolders for the photos.

   For reference, Kinect Adventures! saves are usually under
   `Content/<profile>/4D5308ED/00000001` and have filenames beginning with
   `PM9_` (usually without a `.jpg` extension). `4D5308ED` is the game's title
   ID. Raw disk images are not supported.
4. In the app, select the copied folder, choose an **Export folder**, and
   extract the photos.

### Run the GUI from Python source

Requires Python 3.10+ on Windows, or 3.11+ on Linux and macOS. Linux also needs the
`apt` packages from [Install with Python instead](#install-with-python-instead). From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python KinectPhotos.pyw
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python KinectPhotos.pyw
```

The same environment also runs the CLI, for example on Linux and macOS:

```sh
.venv/bin/python -m kinect_photos --help
```

## Limitations

- Select exported individual Xbox files or their containing folders. The app
  does not read raw USB/disk images or ZIP archives.
- Recovery finds complete, contiguous JPEG data. It cannot reconstruct missing
  or fragmented data, or decode `SouvenirRecording` animations.
- `GameProgress` saves and unrelated games are not photo sources and are
  excluded from discovery.
- Dates come from the Xbox clock encoded in a `PM9_*` filename and may be wrong.
  If that date is invalid, the list can show a file-modified date instead; this
  may reflect when files were copied to a backup.
- Preview decoding is optional. A photo that cannot be previewed may still be
  recoverable as a complete JPEG.
- The Linux app is tested on Ubuntu 24.04 and 26.04, Debian 13, Fedora 45, openSUSE
  Tumbleweed, and Arch Linux. The macOS app is tested on macOS 13 with an Intel processor and,
  automatically, on a current macOS with an Apple chip.

## Contributing

Bug reports, documentation improvements, and pull requests are welcome. Please
avoid including personal Xbox saves or recovered photos in issues or changes.
Use [GitHub Issues](https://github.com/NightMean/kinect-adventures-photo-extractor/issues)
for bugs and questions, and submit changes through
[GitHub Pull Requests](https://github.com/NightMean/kinect-adventures-photo-extractor/pulls).

From the repository root, install the build dependencies, run the tests, and
build the app for your system with:

```sh
python -m pip install -e ".[build]"
python -m unittest discover -s tests -v
python tools/build_app.py
```

The download files are written to `dist/desktop`.

## Support this project

<p align="center"><sub><sub>
  <a href="https://github.com/sponsors/NightMean"><img src="https://raw.githubusercontent.com/NightMean/NightMean/main/assets/sponsors/sponsor-github.png" width="184" height="37" alt="Sponsor NightMean on GitHub"></a>
  <a href="https://www.buymeacoffee.com/nightmean"><img src="https://raw.githubusercontent.com/NightMean/NightMean/main/assets/sponsors/sponsor-buy-me-a-coffee.png" width="132" height="37" alt="Buy me a coffee"></a>
  <a href="https://ko-fi.com/nightmean"><img src="https://raw.githubusercontent.com/NightMean/NightMean/main/assets/sponsors/sponsor-ko-fi.png" width="184" height="37" alt="Support me on Ko-fi"></a>
</sub></sub></p>

## License

Licensed under the [MIT License](LICENSE).

This independent project is not affiliated with, endorsed by, or sponsored by
Microsoft or Xbox.
