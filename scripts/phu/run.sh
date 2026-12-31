source /home/claude/b3d/bin/activate; exec python -W ignore "$@" 2>&1 | grep -vE "^(Fra|Saved|Time)|^$|Deprec| render  |rendering"
