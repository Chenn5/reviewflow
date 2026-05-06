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

on _joinTexts(xs, sep)
    set oldDelims to AppleScript's text item delimiters
    set AppleScript's text item delimiters to sep
    set outText to xs as text
    set AppleScript's text item delimiters to oldDelims
    return outText
end _joinTexts

on _hasAnyText(haystack, needles)
    set h to haystack as text
    repeat with needle in needles
        if h contains (needle as text) then return true
    end repeat
    return false
end _hasAnyText

on _isRunJavaScriptTitle(titleText)
    if titleText is missing value then return false
    set t to titleText as text
    if not (t contains "JavaScript" or t contains "Javascript") then return false
    return my _hasAnyText(t, {"Run", "Execute", "Evaluate", "运行", "执行", "執行", "實行", "実行"})
end _isRunJavaScriptTitle

on _isRunJavaScriptWindowTitle(titleText)
    if titleText is missing value then return false
    set t to titleText as text
    if my _isRunJavaScriptTitle(t) then return true
    if t is "JavaScript" then return true
    return false
end _isRunJavaScriptWindowTitle

on _raiseExistingRunJavaScriptWindow(procName)
    try
        tell application "System Events"
            tell process procName
                repeat with winRef in every window
                    try
                        set n to name of winRef
                        if my _isRunJavaScriptWindowTitle(n) then
                            perform action "AXRaise" of winRef
                            delay 0.4
                            return true
                        end if
                    end try
                end repeat
            end tell
        end tell
    end try
    return false
end _raiseExistingRunJavaScriptWindow

on _focusRunJavaScriptEditor(procName)
    try
        tell application "System Events"
            tell process procName
                repeat with winRef in every window
                    try
                        set n to name of winRef
                        if my _isRunJavaScriptWindowTitle(n) then
                            perform action "AXRaise" of winRef
                            try
                                set value of attribute "AXMain" of winRef to true
                            end try
                            delay 0.2
                            try
                                repeat with uiElem in entire contents of winRef
                                    try
                                        if role of uiElem is "AXTextArea" then
                                            set focused of uiElem to true
                                            click uiElem
                                            delay 0.2
                                            return true
                                        end if
                                    end try
                                end repeat
                            end try
                            try
                                set winPos to position of winRef
                                set clickX to (item 1 of winPos) + 120
                                set clickY to (item 2 of winPos) + 140
                                click at {clickX, clickY}
                                delay 0.2
                                return true
                            end try
                            return true
                        end if
                    end try
                end repeat
            end tell
        end tell
    end try
    return false
end _focusRunJavaScriptEditor

on _closeExistingRunJavaScriptWindow(procName)
    repeat with winName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript", "執行 JavaScript"}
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

on _clickRunJavaScriptInMenu(menuRef, trail, depth)
    if depth > 4 then return ""
    try
        tell application "System Events"
            repeat with itemRef in every menu item of menuRef
                try
                    set itemName to name of itemRef
                    if itemName is not missing value and my _isRunJavaScriptTitle(itemName) then
                        click itemRef
                        return trail & ">" & (itemName as text)
                    end if
                end try

                try
                    if exists menu 1 of itemRef then
                        set childName to name of itemRef
                        if childName is missing value then set childName to "(untitled)"
                        click itemRef
                        delay 0.2
                        set found to my _clickRunJavaScriptInMenu(menu 1 of itemRef, trail & ">" & (childName as text), depth + 1)
                        if found is not "" then return found
                    end if
                end try
            end repeat
        end tell
    end try
    return ""
end _clickRunJavaScriptInMenu

on _menuTree(menuRef, trail, depth)
    set xs to {}
    if depth > 3 then return xs
    try
        tell application "System Events"
            repeat with itemRef in every menu item of menuRef
                try
                    set itemName to name of itemRef
                    if itemName is missing value then set itemName to "(untitled)"
                    set itemTrail to trail & ">" & (itemName as text)
                    set end of xs to itemTrail
                    try
                        if exists menu 1 of itemRef then
                            set childItems to my _menuTree(menu 1 of itemRef, itemTrail, depth + 1)
                            repeat with childItem in childItems
                                set end of xs to childItem as text
                            end repeat
                        end if
                    end try
                end try
            end repeat
        end tell
    end try
    return xs
end _menuTree

on _menuBarTree(procName)
    set xs to {}
    try
        tell application "System Events"
            tell process procName
                repeat with barItem in every menu bar item of menu bar 1
                    try
                        set barName to name of barItem
                        if barName is missing value then set barName to "(untitled)"
                        click barItem
                        delay 0.15
                        set end of xs to barName as text
                        try
                            set childItems to my _menuTree(menu 1 of barItem, barName as text, 0)
                            repeat with childItem in childItems
                                set end of xs to childItem as text
                            end repeat
                        end try
                    end try
                end repeat
            end tell
        end tell
    end try
    return xs
end _menuBarTree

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

on _openRunJavaScriptViaHelpSearch(procName)
    -- Last-resort UI route: macOS Help menu search can invoke menu items even
    -- when System Events cannot enumerate Zotero's localized menu tree.
    repeat with queryText in {"Run JavaScript", "JavaScript", "运行 JavaScript", "执行 JavaScript", "執行 JavaScript"}
        try
            tell application "System Events"
                tell process procName
                    set frontmost to true
                    keystroke "/" using {command down, shift down}
                    delay 0.35
                    keystroke "a" using command down
                    delay 0.05
                    keystroke (queryText as text)
                    delay 0.6
                    key code 125
                    delay 0.15
                    key code 36
                end tell
            end tell
            delay 0.9
            if my _raiseExistingRunJavaScriptWindow(procName) then return "help-search:" & (queryText as text)
        end try
    end repeat
    return ""
end _openRunJavaScriptViaHelpSearch

on _openRunJavaScriptViaToolsDeveloper(procName)
    -- Zotero 7 commonly exposes the runner as
    -- Tools/工具 > Developer/开发者 > Run JavaScript. Enumerating nested
    -- menus recursively is flaky on some localized macOS/Zotero builds, so
    -- try this exact path before the broader scans.
    repeat with toolsName in {"Tools", "工具"}
        try
            tell application "System Events"
                tell process procName
                    if exists menu bar item (contents of toolsName) of menu bar 1 then
                        click menu bar item (contents of toolsName) of menu bar 1
                        delay 0.25
                        set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                        repeat with devName in {"Developer", "开发者", "开发人员"}
                            try
                                if exists menu item (contents of devName) of toolsMenu then
                                    click menu item (contents of devName) of toolsMenu
                                    delay 0.25
                                    set devMenu to menu 1 of menu item (contents of devName) of toolsMenu
                                    repeat with runName in {"Run JavaScript", "Run JavaScript…", "运行 JavaScript", "执行 JavaScript", "執行 JavaScript"}
                                        try
                                            if exists menu item (contents of runName) of devMenu then
                                                click menu item (contents of runName) of devMenu
                                                return (toolsName as text) & ">" & (devName as text) & ">" & (runName as text)
                                            end if
                                        end try
                                    end repeat
                                end if
                            end try
                        end repeat
                    end if
                end tell
            end tell
        end try
    end repeat
    return ""
end _openRunJavaScriptViaToolsDeveloper

on _openRunJavaScript()
    set procName to my _procName()
    tell application "System Events"
        tell process procName
            set frontmost to true
        end tell
    end tell

    -- Zotero keeps the JavaScript runner open after execution. Reuse it when
    -- present; this avoids menu lookup entirely on systems where the runner
    -- window is frontmost and the full Zotero menu bar is unavailable.
    if my _raiseExistingRunJavaScriptWindow(procName) then return "existing-window"
    my _raiseLibraryWindow(procName)

    -- Strategy 0: exact Zotero 7 nested path. This is the most reliable route
    -- on Chinese-localized Zotero where the parent menu is "工具" but the child
    -- command remains "Run JavaScript".
    set exactPathFound to my _openRunJavaScriptViaToolsDeveloper(procName)
    if exactPathFound is not "" then return exactPathFound

    -- Strategy 1: search inside Tools/工具 regardless of the exact Developer
    -- submenu title or localization.
    repeat with toolsName in {"Tools", "工具"}
        try
            tell application "System Events"
                tell process procName
                    click menu bar item (contents of toolsName) of menu bar 1
                    delay 0.25
                    set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                end tell
            end tell
            set found to my _clickRunJavaScriptInMenu(toolsMenu, contents of toolsName, 0)
            if found is not "" then return found
        end try
    end repeat

    -- Strategy 2: scan every openable menu bar item. This catches Zotero builds
    -- or language packs that move Developer/Run JavaScript.
    try
        tell application "System Events"
            tell process procName
                repeat with barItem in every menu bar item of menu bar 1
                    try
                        set barName to name of barItem
                        if barName is missing value then set barName to "(untitled)"
                        click barItem
                        delay 0.25
                        set found to my _clickRunJavaScriptInMenu(menu 1 of barItem, barName as text, 0)
                        if found is not "" then return "menu-scan:" & found
                    end try
                end repeat
            end tell
        end tell
    end try

    -- Strategy 3: exact historical paths kept for older Zotero/macOS AX quirks.
    repeat with toolsName in {"Tools", "工具"}
        try
            tell application "System Events"
                tell process procName
                    click menu bar item (contents of toolsName) of menu bar 1
                    delay 0.25
                    set toolsMenu to menu 1 of menu bar item (contents of toolsName) of menu bar 1
                end tell
            end tell
            repeat with runName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript", "執行 JavaScript"}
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

    -- Strategy 4: top-level Developer/开发者 menu.
    repeat with devBarName in {"Developer", "开发者", "开发人员"}
        try
            tell application "System Events"
                tell process procName
                    click menu bar item (contents of devBarName) of menu bar 1
                    delay 0.25
                    set devMenu to menu 1 of menu bar item (contents of devBarName) of menu bar 1
                end tell
            end tell
            repeat with runName in {"Run JavaScript", "运行 JavaScript", "执行 JavaScript", "執行 JavaScript"}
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

    -- Strategy 5: macOS Help menu search. This is slower but often succeeds
    -- when Accessibility exposes keystrokes but not menu item names.
    set helpSearchFound to my _openRunJavaScriptViaHelpSearch(procName)
    if helpSearchFound is not "" then return helpSearchFound

    -- Build a helpful localized error with discovered menu titles.
    try
        set titlesText to my _joinTexts(my _menuBarTree(procName), " | ")
        if titlesText is not "" then error "run_js_menu_not_found: " & titlesText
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
                my _focusRunJavaScriptEditor(procName)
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
            # Zotero's menu bar can briefly be unavailable while focus returns
            # from another app or while the JavaScript runner settles.
            time.sleep(0.8)

    stdout = ((last_proc.stdout if last_proc else "") or "").strip()
    stderr = ((last_proc.stderr if last_proc else "") or "").strip()
    exit_code = last_proc.returncode if last_proc else 1
    msg = "Zotero auto-apply failed after 3 attempts. Check that Zotero is running, that Terminal / ReviewFlow.app has Accessibility permission, and that the Zotero menu contains 'Run JavaScript'."
    if stderr:
        msg += f" AppleScript error: {stderr}"
    if "run_js_menu_not_found" in stderr:
        msg += " Tip: open Zotero's Tools -> Developer -> Run JavaScript window once manually and rerun `reviewflow-library-ops apply-execution --plan-id <plan_id>`; the auto-applier can now reuse an already-open runner window."
    if "不允许发送按键" in stderr or "not allowed to send keystrokes" in stderr:
        msg += " Tip: grant macOS Privacy & Security permissions for the process that runs the watcher. Add ReviewFlow.app and, if the watcher is launched from SSH/CLI, /usr/bin/osascript (or the terminal app) to Accessibility/Input Monitoring, then restart the watcher."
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
