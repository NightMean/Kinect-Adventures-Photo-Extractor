# Changelog

All notable changes to Kinect Adventures Photo Extractor are documented here.

## [1.1.0] - 2026-12-26

### Added

- Desktop app on Linux and macOS, with ready-made downloads.
- Dropping a folder on the Windows program opens it in the app.
- Names for screen readers.

### Changed

- The CLI takes only Kinect Adventures photo files from folders. It reports files
  it cannot read and damaged images, and creates no ZIP when there are no photos.
- Rescan selects new photos and keeps your other choices.

### Fixed

- The Windows app no longer hangs when it cannot write to the export folder.
- The window fits small screens and is sharp on high-resolution screens.
- Saving works on FAT and exFAT drives on Linux and macOS.
- One photo with damaged date information no longer stops the other photos in the
  same save file.
- Files in OneDrive folders are not mistaken for links.
- Choosing the photo folder as the export folder no longer empties the list.

## [1.0.0] - 2026-10-23

First stable release.

### Added

- Windows desktop app for scanning exported Xbox 360 folders and recovering
  Kinect Adventures! photos.
- Photo discovery, selection, previews, date sorting, progress reporting, and
  cancellation.
- Optional embedding of valid filename dates into JPEG EXIF metadata without
  recompressing the image.
- Python 3.10+ command-line extractor for creating ZIP archives.
- Recovery report describing saved, skipped, and failed files.
- In-app guide for copying Xbox 360 saves from newer USB storage and older
  FATX/XTAF-formatted drives.

### Limitations

- The app reads exported individual save files and folders, not raw USB or disk
  images.
- Older Xbox-formatted drives may require a separate storage browser to copy
  the save files to the computer first.
- Missing, fragmented, or incomplete JPEG data cannot be reconstructed.
