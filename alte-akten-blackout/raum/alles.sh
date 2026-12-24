#!/bin/bash
# alle 3D-Szenen groß rechnen: raum/alles.sh [szene,szene…]; Proben und Größe wie in Fall 04
cd "$(dirname "$0")/.."; export EGL_PLATFORM=surfaceless
for n in $(echo ${1:-stadt,bruecke,karte,kreuzung,handy,litfass,akte,steckdose,markt,klinik,briefe,block,laeden,strasse,zimmer,heizkoerper,turnhalle,kalender,bruecke_herbst} | tr , ' '); do $BPY -W ignore raum/szenen3d.py $n 900 1600 ${PROBEN:-16} 2>&1 | grep "bauen\|FEHLER\|Error"; done
