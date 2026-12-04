#!/bin/bash
#
# Simulate the Keyboardio Model 100 butterfly key for testing the hotkey helper
# WITHOUT the physical keyboard. The butterfly key sends a plain F18 (virtual
# key code 0x4F / 79, no modifiers); this posts that exact keyDown+keyUp via
# CGEvent, which fires the Carbon global hotkey the helper registers.
#
# Posting synthetic key events needs Accessibility permission for the app that
# runs this script (iTerm/Terminal/etc). If it isn't granted, the script asks
# for it and exits 2 — grant it in
#   System Settings > Privacy & Security > Accessibility
# then re-run.
set -eu

/usr/bin/xcrun swift - <<'SWIFT'
import CoreGraphics
import Foundation

let keyCode: CGKeyCode = 0x4F  // kVK_F18 — what the butterfly key emits

guard CGPreflightPostEventAccess() else {
    CGRequestPostEventAccess()
    FileHandle.standardError.write(Data(
        "Accessibility permission required to post key events. Grant it to the app running this script in System Settings > Privacy & Security > Accessibility, then re-run.\n".utf8))
    exit(2)
}

let source = CGEventSource(stateID: .hidSystemState)
for keyDown in [true, false] {
    guard let event = CGEvent(keyboardEventSource: source, virtualKey: keyCode, keyDown: keyDown) else {
        FileHandle.standardError.write(Data("Could not create the F18 event.\n".utf8))
        exit(1)
    }
    event.flags = []
    event.post(tap: .cghidEventTap)
    usleep(40_000)
}
print("Posted F18 (butterfly key) keyDown+keyUp.")
SWIFT
