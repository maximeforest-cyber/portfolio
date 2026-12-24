#!/bin/bash
# rendre.sh mode largeur echantillons
cd /mnt/c; D=$(wslpath -w ${BUREAU:?dossier de travail})
time "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P "$D\\scene.py" -- "$D" $1 $2 $3 2>&1 | tr -d '\r' | grep -vE "^Fra:|Sample|^$" | tail -${4:-14}
