#!/bin/sh
# Prints the environment facts that the env-rules skill records, from the
# project directory. It only reads, reports credentials by presence only, and
# redacts credentials in URLs.

package_managers='apt-get dnf apk pacman zypper brew nix'
ssh_keys='id_ed25519 id_ecdsa id_rsa'

redact() { sed 's|://[^/@]*@|://***@|'; }

root=$(git rev-parse --show-toplevel 2>/dev/null || pwd -P)
echo '== system'
uname -sm
if command -v systemd-detect-virt >/dev/null 2>&1; then systemd-detect-virt; fi
if [ -f /.dockerenv ] || [ -f /run/.containerenv ]; then echo 'container marker file found'; fi
echo '== filesystems: project, then home'
for d in "$root" "$HOME"; do
  if command -v findmnt >/dev/null 2>&1; then findmnt -n -o TARGET,FSTYPE -T "$d"; else df -P "$d" | tail -n 1; fi
done
echo '== package managers'
for t in $package_managers; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t"; fi
done
echo '== sudo'
if sudo -n true >/dev/null 2>&1; then echo 'works without a password'; else echo 'needs a password, or is missing'; fi
echo '== git'
git config user.email >/dev/null || echo 'identity: user.email is not set'
git config user.name >/dev/null || echo 'identity: user.name is not set'
git remote -v | redact
git config core.hooksPath || true
echo '== credentials (presence only)'
for k in $ssh_keys; do
  if [ -f "$HOME/.ssh/$k" ]; then echo "ssh key: $k"; fi
done
# A helper can be an inline shell function holding a token, so print only
# its first word, such as "store" or the helper program.
git config --get-regexp '^credential\..*helper$' | awk 'NF > 1 { print $1, $2 }' | redact
