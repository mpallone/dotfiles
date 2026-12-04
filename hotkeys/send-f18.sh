#!/bin/bash
#
# Simulate the Keyboardio Model 100 butterfly key for testing the hotkey helper
# WITHOUT the physical keyboard. The butterfly key sends a plain F18 (virtual
# key code 79).
#
# This posts F18 via System Events. A raw CGEvent to the HID tap does NOT reach
# the path Carbon's RegisterEventHotKey listens on (verified: it posts but the
# helper never fires), whereas a System Events key code is dispatched through
# the normal session path and triggers the global hotkey.
#
# Needs Accessibility permission for the app that runs this script
# (iTerm/Terminal/etc): System Settings > Privacy & Security > Accessibility.
# (The real hardware key needs no such permission.)
set -eu

osascript -e 'tell application "System Events" to key code 79'
echo "Posted F18 (butterfly key) via System Events."
