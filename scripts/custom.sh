#!/bin/bash
# =============================================================================
#  custom.sh  -  Batocera boot hook (place at /userdata/system/custom.sh)
# -----------------------------------------------------------------------------
#  Batocera runs this on every boot. We use it to launch the virtual gamepad.
#
#  The `pkill` is not optional: if a second copy of the script starts, it fails
#  to grab the GPIO lines ("OSError: Device or resource busy") and can drag
#  EmulationStation into a crash loop. So we make sure only one runs.
#
#  Install:
#    cp custom.sh /userdata/system/custom.sh
#    chmod +x /userdata/system/custom.sh
# =============================================================================

mkdir -p /userdata/system/logs
pkill -9 -f gamepad_gpio 2>/dev/null
sleep 1
python3 /userdata/system/scripts/gamepad_gpio.py \
    >> /userdata/system/logs/gamepad.log 2>&1 &
