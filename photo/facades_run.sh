#!/bin/bash
# all facades, the sides that face the quad first
cd ~/far-above; f="$HOME/opt/bin/sp photo/facade_all.py"
$f lincoln --side w; $f sibley --side s; $f goldwin-smith --side w; $f tjaden --side s; $f stimson --side n; $f olin-library --side n; $f morrill --side e; $f mcgraw-hall --side e
$f mcgraw-tower; $f uris-library
$f morrill --side wns; $f mcgraw-hall --side swn; $f white --side swn; $f tjaden --side ewn; $f lincoln --side sne; $f goldwin-smith --side nse; $f olin-library --side ews; $f sibley --side wen; $f stimson --side ews
