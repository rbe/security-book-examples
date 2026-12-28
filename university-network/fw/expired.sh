#!/bin/sh
# expired.sh: shows temporary rules whose date has passed
today=$(date +%Y-%m-%d)
for f in "$@"; do
    awk -v today="$today" -v file="$f" '
        match($0, /until [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/) {
            date = substr($0, RSTART + 6, 10)
            if (date < today)
                print file ":" FNR ": expired on " date ": " $0
        }' "$f"
done
