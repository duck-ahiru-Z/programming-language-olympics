#!/usr/bin/env bash
set -euo pipefail
if [[ ${1:-} != --install ]]; then
  for x in python3 gcc g++ node javac java go taskset; do command -v "$x" || true; done
  test -x /usr/bin/time && /usr/bin/time --version | head -n 1
  echo '不足があれば大学の規則を確認して bash scripts/setup.sh --install を実行。'
  echo 'This check is read-only. Review university rules before installing packages.'
  echo 'If installation is permitted, run: OLYMPICS_ALLOW_APT_INSTALL=YES bash scripts/setup.sh --install'
  exit 0
fi
if [[ ${OLYMPICS_ALLOW_APT_INSTALL:-} != YES ]]; then
  echo 'APT installation is opt-in. Confirm university rules before proceeding.' >&2
  exit 2
fi
sudo apt-get update
sudo apt-get install --no-install-recommends -y python3 gcc g++ nodejs openjdk-17-jdk-headless golang-go time util-linux
