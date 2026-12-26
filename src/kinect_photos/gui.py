"""Launch the custom wxPython browser, or a headless whole-folder recovery."""

import argparse
from pathlib import Path
import sys

from .cli import TEXT
from .identity import app_identity
from .recovery import recover_folder


def create_app():
    """Create the wx application with the light colours that the window is designed for."""
    import wx

    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()  # Otherwise Windows shows a stretched, blurry window.
    app = wx.App(False)
    app.SetAppName(TEXT['app_title'])
    app.SetAppearance(wx.App.Appearance.Light)
    return app


def launch() -> int:
    identity = app_identity()
    # Windows passes a folder that is dropped on the program as its only argument.
    dropped = Path(sys.argv[1]) if len(sys.argv) == 2 and Path(sys.argv[1]).is_dir() else None
    if len(sys.argv) > 1 and not dropped:
        parser = argparse.ArgumentParser(description=TEXT['folder_description'])
        parser.add_argument('-V', '--version', action='version', version=identity.version)
        parser.add_argument('--input-folder', required=True, type=Path)
        parser.add_argument('--output-folder', required=True, type=Path)
        args = parser.parse_args()
        try:
            report, path = recover_folder(args.input_folder, args.output_folder, version=identity.version)
        except (ValueError, OSError) as exc:
            print(TEXT.get(str(exc), TEXT['folder_io_error']), file=sys.stderr)
            return 1
        print(TEXT['folder_summary'].format(recovered=report.recovered, existing=report.existing,
                                           skipped=report.skipped, failed=report.failed))
        print(TEXT['report_saved'].format(path=path))
        if report.discovery_issue_count:
            print(TEXT['discovery_issues'].format(count=report.discovery_issue_count))
        if not report.recovered and not report.existing:
            print(TEXT['no_photos'])
        return 0 if report.recovered + report.existing and not report.failed and not report.discovery_issue_count else 1
    from .desktop import MainFrame

    app = create_app()
    frame = MainFrame()
    frame.Show()
    if dropped:
        frame.load_folder(dropped)
    app.MainLoop()
    return 0
