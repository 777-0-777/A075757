#!/bin/sh
# usage: THREADS=1|2 PROVE=1|0 sh one757.sh N
n=$1
T=${THREADS:-1}
P=${PROVE:-1}
if [ "$T" -gt 1 ]; then PS=8G; else PS=3G; fi
printf 'default(nbthreads, %s)\ndefault(threadsizemax, "3G")\ndefault(parisizemax, "%s")\nread("check757.gp")\nprint(%s, "  ", check(%s, %s))\n' "$T" "$PS" "$n" "$n" "$P" > run757_$n.gp
timeout 19000 gp -q run757_$n.gp < /dev/null 2>/dev/null > res757_$n.txt
