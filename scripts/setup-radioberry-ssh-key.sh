#!/usr/bin/env bash
# Set up SSH public-key login to a Radioberry host, and optional passwordless sudo.
#
# Sudo does not authenticate with your SSH private key. After key-based login,
# this can install a NOPASSWD sudoers drop-in so `sudo` no longer asks for a
# password over that session.
#
# Run this on the machine that already reaches the Pi (your laptop/desktop),
# not inside this cloud agent (it cannot see radioberry01 on your LAN).
#
# Usage:
#   ./scripts/setup-radioberry-ssh-key.sh [user@]host
#   ./scripts/setup-radioberry-ssh-key.sh kj5skj@radioberry01
#   ./scripts/setup-radioberry-ssh-key.sh --no-sudo --hostname 10.10.24.46 radioberry01
#
# Defaults: alias radioberry01 → 10.10.24.46 (KJ5SKJ LAN)
#
set -euo pipefail

DO_SUDO=1
TARGET=""
HOSTNAME_OVERRIDE=""
DEFAULT_HOST_ALIAS="radioberry01"
DEFAULT_HOST_IP="10.10.24.46"

usage() {
  sed -n '2,18p' "$0" | sed 's/^# \?//'
  exit "${1:-0}"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage 0 ;;
    --no-sudo) DO_SUDO=0; shift ;;
    --hostname)
      HOSTNAME_OVERRIDE="${2:-}"
      [[ -n "${HOSTNAME_OVERRIDE}" ]] || { echo "--hostname needs a value" >&2; exit 1; }
      shift 2
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage 1
      ;;
    *)
      TARGET="$1"
      shift
      ;;
  esac
done

TARGET="${TARGET:-${DEFAULT_HOST_ALIAS}}"
if [[ "$TARGET" != *@* ]]; then
  TARGET="${USER}@${TARGET}"
fi

REMOTE_USER="${TARGET%%@*}"
HOST_ALIAS="${TARGET#*@}"
# If they passed an IP as the host, use it directly; otherwise default alias → LAN IP.
if [[ "${HOST_ALIAS}" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  HOST_IP="${HOSTNAME_OVERRIDE:-${HOST_ALIAS}}"
  HOST_ALIAS="${DEFAULT_HOST_ALIAS}"
else
  HOST_IP="${HOSTNAME_OVERRIDE:-}"
  if [[ -z "${HOST_IP}" && "${HOST_ALIAS}" == "${DEFAULT_HOST_ALIAS}" ]]; then
    HOST_IP="${DEFAULT_HOST_IP}"
  fi
  HOST_IP="${HOST_IP:-${HOST_ALIAS}}"
fi
CONNECT_TARGET="${REMOTE_USER}@${HOST_IP}"

KEY_TYPE="ed25519"
KEY_PATH="${HOME}/.ssh/id_${KEY_TYPE}_radioberry"
COMMENT="${USER}@$(hostname -s)-radioberry"

umask 077
mkdir -p "${HOME}/.ssh"
chmod 700 "${HOME}/.ssh"

if [[ ! -f "${KEY_PATH}" ]]; then
  echo "Generating ${KEY_TYPE} key: ${KEY_PATH}"
  ssh-keygen -t "${KEY_TYPE}" -a 64 -f "${KEY_PATH}" -C "${COMMENT}" -N ""
else
  echo "Using existing key: ${KEY_PATH}"
fi

PUB="${KEY_PATH}.pub"
[[ -f "${PUB}" ]] || { echo "Missing public key: ${PUB}" >&2; exit 1; }

echo "Installing public key on ${CONNECT_TARGET} (alias ${HOST_ALIAS}) ..."
# Prefer ssh-copy-id when available; fall back to a remote append.
if command -v ssh-copy-id >/dev/null 2>&1; then
  ssh-copy-id -i "${PUB}" "${CONNECT_TARGET}"
else
  PUB_LINE="$(cat "${PUB}")"
  ssh -o StrictHostKeyChecking=accept-new "${CONNECT_TARGET}" \
    "umask 077; mkdir -p ~/.ssh; chmod 700 ~/.ssh; touch ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys; grep -qxF '${PUB_LINE}' ~/.ssh/authorized_keys || echo '${PUB_LINE}' >> ~/.ssh/authorized_keys"
fi

# Ensure a convenient Host entry without forcing it if one already exists.
CFG="${HOME}/.ssh/config"
if [[ -f "${CFG}" ]] && grep -qE "^Host[[:space:]]+${HOST_ALIAS}([[:space:]]|\$)" "${CFG}"; then
  echo "SSH config already has a Host ${HOST_ALIAS} entry — leaving it alone."
else
  echo "Appending Host ${HOST_ALIAS} → ${HOST_IP} to ${CFG}"
  {
    echo ""
    echo "Host ${HOST_ALIAS}"
    echo "  HostName ${HOST_IP}"
    echo "  User ${REMOTE_USER}"
    echo "  IdentityFile ${KEY_PATH}"
    echo "  IdentitiesOnly yes"
  } >> "${CFG}"
  chmod 600 "${CFG}"
fi

echo "Testing key login (BatchMode) ..."
ssh -i "${KEY_PATH}" -o IdentitiesOnly=yes -o BatchMode=yes -o PreferredAuthentications=publickey \
  "${CONNECT_TARGET}" 'echo "OK: key auth as $(whoami)@$(hostname)"'

if [[ "${DO_SUDO}" -eq 1 ]]; then
  echo "Configuring passwordless sudo for ${REMOTE_USER} ..."
  # Prompt once with the existing password (if any), then install a drop-in.
  # Uses a root-owned file under /etc/sudoers.d with visudo syntax check.
  DROPIN="90-${REMOTE_USER}-nopasswd"
  ssh -t -i "${KEY_PATH}" -o IdentitiesOnly=yes "${CONNECT_TARGET}" bash -s <<EOF
set -euo pipefail
TMP=\$(mktemp)
echo '${REMOTE_USER} ALL=(ALL) NOPASSWD:ALL' > "\$TMP"
chmod 440 "\$TMP"
sudo cp "\$TMP" /etc/sudoers.d/${DROPIN}
sudo chmod 440 /etc/sudoers.d/${DROPIN}
sudo visudo -cf /etc/sudoers.d/${DROPIN}
rm -f "\$TMP"
sudo -n true
echo "OK: passwordless sudo for ${REMOTE_USER}"
EOF
fi

cat <<EOF

Done.

  ssh ${HOST_ALIAS}
  # or: ssh -i ${KEY_PATH} ${CONNECT_TARGET}

Private key stays on this machine only (${KEY_PATH}).
Never commit it, and never paste it into chat.
EOF
