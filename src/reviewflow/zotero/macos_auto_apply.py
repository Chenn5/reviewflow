from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AutoApplyResult:
    ok: bool
    method: str
    message: str
    exit_code: int = 0
    stdout: str = ""
    stderr: str = ""


def _osascript_source() -> str:
    return r'''
on _procName()
    tell application "System Events"
        if exists process "Zotero" then return "Zotero"
        if exists process "zotero" then return "zotero"
    end tell
    error "zotero_process_not_found"
end _procName

on _menuTitles(menuRef)
    set xs to {}
    try
        tell application "System Events"
            repeat with mi in every menu item of menuRef
                try
                    set end of xs to name of mi
                end try
            end repeat
        end tell
    end try
    return xs
end _menuTitles

on _closeExistingRunJavaScriptWindow(procName)
    repeat with winName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript"}
        try
            tell application "System Events"
                tell process procName
                    if exists window (contents of winName) then
                        click button 1 of window (contents of winName)
                        delay 0.4
                        return true
                    end if
                end tell
            end tell
        end try
    end repeat
    return false
end _closeExistingRunJavaScriptWindow

on _raiseLibraryWindow(procName)
    try
        tell application "System Events"
            tell process procName
                repeat with winRef in every window
                    try
                        set n to name of winRef
                        if n contains "Zotero" or n contains "文献库" then
                            perform action "AXRaise" of winRef
                            delay 0.4
                            return true
                        end if
                    end try
                end repeat
            end tell
        end tell
    end try

    repeat with windowMenuName in {"Window", "窗口"}
        try
            tell application "System Events"
                tell process procName
                    if exists menu bar item (contents of windowMenuName) of menu bar 1 then
                        set windowMenu to menu 1 of menu bar item (contents of windowMenuName) of menu bar 1
                        repeat with itemRef in every menu item of windowMenu
                            try
                                set n to name of itemRef
                                if n is not missing value and (n contains "Zotero" or n contains "文献库" or n is "Library") then
                                    click itemRef
                                    delay 0.7
                                    return true
                                end if
                            end try
                        end repeat
                    end if
                end tell
            end tell
        end try
    end repeat
    return false
end _raiseLibraryWindow

on _openRunJavaScript()
    set procName to my _procName()
    tell application "System Events"
        tell process procName
            set frontmost to true
        end tell
    end tell

    -- Zotero keeps the JavaScript runner open after execution. When that
    -- window is frontmost, the app menu bar can collapse to Apple/Zotero only,
    -- so close any stale runner before trying to open a fresh one from menus.
    my _closeExistingRunJavaScriptWindow(procName)
    my _raiseLibraryWindow(procName)

    -- Strategy 1: Tools/工具 -> Developer/开发者 -> Run JavaScript/运行 JavaScript
    repeat with toolsName in {"Tools", "工具"}
        try
            tell application "System Events"
                tell process procName
                    set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                end tell
            end tell
            repeat with devName in {"Developer", "开发者"}
                try
                    tell application "System Events"
                        set devMenu to menu 1 of menu item (contents of devName) of toolsMenu
                    end tell
                    repeat with runName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript"}
                        try
                            tell application "System Events"
                                if exists menu item (contents of runName) of devMenu then
                                    click menu item (contents of runName) of devMenu
                                    return "tools>developer>run"
                                end if
                            end tell
                        end try
                    end repeat
                end try
            end repeat
        end try
    end repeat

    -- Strategy 2: Tools/工具 -> Run JavaScript/运行 JavaScript (legacy/fallback)
    repeat with toolsName in {"Tools", "工具"}
        try
            tell application "System Events"
                tell process procName
                    set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                end tell
            end tell
            repeat with runName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript"}
                try
                    tell application "System Events"
                        if exists menu item (contents of runName) of toolsMenu then
                            click menu item (contents of runName) of toolsMenu
                            return "tools>run"
                        end if
                    end tell
                end try
            end repeat
        end try
    end repeat

    -- Strategy 3: top-level Developer/开发者 menu
    repeat with devBarName in {"Developer", "开发者"}
        try
            tell application "System Events"
                tell process procName
                    set devMenu to menu 1 of menu bar item (contents of devBarName) of menu bar 1
                end tell
            end tell
            repeat with runName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript"}
                try
                    tell application "System Events"
                        if exists menu item (contents of runName) of devMenu then
                            click menu item (contents of runName) of devMenu
                            return "developer>run"
                        end if
                    end tell
                end try
            end repeat
        end try
    end repeat

    -- Build a helpful localized error with discovered menu titles.
    try
        set titlesText to ""
        repeat with toolsName in {"Tools", "工具"}
            try
                tell application "System Events"
                    tell process procName
                        set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                    end tell
                end tell
                set titlesText to (my _menuTitles(toolsMenu)) as text
                exit repeat
            end try
        end repeat
        error "run_js_menu_not_found: " & titlesText
    end try

    error "run_js_menu_not_found"
end _openRunJavaScript

on run argv
    if (count of argv) is less than 1 then error "missing_js_path"
    set jsPath to item 1 of argv
    set oldClipboard to the clipboard
    try
        set jsText to do shell script "/bin/cat " & quoted form of jsPath
        set the clipboard to jsText
        tell application "Zotero" to activate
        delay 0.6
        set strategyUsed to my _openRunJavaScript()
        delay 0.9
        tell application "System Events"
            set procName to my _procName()
            tell process procName
                keystroke "a" using command down
                delay 0.2
                keystroke "v" using command down
                delay 0.8
                keystroke "r" using command down
            end tell
        end tell
        delay 0.2
        set the clipboard to oldClipboard
        return strategyUsed
    on error errMsg number errNum
        try
            set the clipboard to oldClipboard
        end try
        error errMsg number errNum
    end try
end run
'''


def auto_apply_js_in_zotero(js_path: str | Path) -> AutoApplyResult:
    path = Path(js_path).expanduser().resolve()
    if not path.exists():
        return AutoApplyResult(False, "local-js", f"JS file not found: {path}")
    if platform.system() != "Darwin":
        return AutoApplyResult(False, "unsupported", "Auto-apply is currently implemented for macOS only. Use the generated *_local_apply.js manually inside Zotero.")
    last_proc: subprocess.CompletedProcess[str] | None = None
    for attempt in range(1, 4):
        proc = subprocess.run(
            ["osascript", "-", str(path)],
            input=_osascript_source(),
            text=True,
            capture_output=True,
            timeout=40,
            check=False,
        )
        stdout = (proc.stdout or "").strip()
        stderr = (proc.stderr or "").strip()
        if proc.returncode == 0:
            detail = f"Strategy={stdout}" if stdout else "Strategy=unknown"
            retry_note = f" after {attempt} attempt(s)" if attempt > 1 else ""
            return AutoApplyResult(True, "osascript", f"Zotero auto-apply triggered{retry_note}. {detail}. If no changes appear, grant Accessibility permission to the terminal/app and try again.", proc.returncode, stdout, stderr)
        last_proc = proc
        if attempt < 3:
            # Zotero's menu bar can briefly be unavailable while a stale Run
            # JavaScript window is closing or focus returns from another app.
            time.sleep(0.8)

    stdout = ((last_proc.stdout if last_proc else "") or "").strip()
    stderr = ((last_proc.stderr if last_proc else "") or "").strip()
    exit_code = last_proc.returncode if last_proc else 1
    msg = "Zotero auto-apply failed after 3 attempts. Check that Zotero is running, that Terminal / ReviewFlow.app has Accessibility permission, and that the Zotero menu contains 'Run JavaScript'."
    if stderr:
        msg += f" AppleScript error: {stderr}"
    return AutoApplyResult(False, "osascript", msg, exit_code, stdout, stderr)


def main() -> None:
    parser = argparse.ArgumentParser(prog="reviewflow-zotero-autoapply", description="Automatically inject a generated ReviewFlow JS bundle into Zotero 7 on macOS.")
    parser.add_argument("--js", required=True, help="Path to *_local_apply.js or local_apply_bundle.js")
    args = parser.parse_args()
    result = auto_apply_js_in_zotero(args.js)
    payload = {
        "ok": result.ok,
        "method": result.method,
        "message": result.message,
        "exit_code": result.exit_code,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "js": str(Path(args.js).expanduser().resolve()),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if not result.ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
