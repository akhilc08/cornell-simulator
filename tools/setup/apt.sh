#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
sudo systemctl stop unattended-upgrades 2>/dev/null
for i in $(seq 40); do sudo fuser /var/lib/dpkg/lock-frontend >/dev/null 2>&1 && sleep 4 || break; done
sudo apt-get update -qq
sudo apt-get install -y -qq gdal-bin libgdal-dev ffmpeg vulkan-tools mesa-utils xvfb jq aria2 unzip zstd rsync imagemagick libxi6 libxkbcommon0 libsm6 libxrender1 libxxf86vm1 libxfixes3 libegl1 libgl1 fonts-liberation fonts-dejavu-core build-essential cmake ninja-build pkg-config >/dev/null
curl -sSL -o /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb && sudo apt-get install -y -qq /tmp/chrome.deb >/dev/null
google-chrome --version; gdalinfo --version; echo APT_DONE
