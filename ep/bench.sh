cd /home/claude/horror-shorts/ep
/usr/bin/time -f %e python3 scene.py $1 test 720 1280 16 $2 2>&1 | grep -E "Error|error|^[0-9.]+$|Traceback" | head
