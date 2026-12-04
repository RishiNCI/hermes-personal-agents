#!/usr/bin/env bash
# Tools used by the agents. Run as root on Ubuntu.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq git curl jq unzip tmux ufw ffmpeg poppler-utils libreoffice-writer-nogui fonts-liberation python3-docx docker.io docker-compose-v2
systemctl enable --now docker
# Hermes Agent
curl -fsSL https://hermes-agent.nousresearch.com/install.sh -o /tmp/hermes-install.sh && bash /tmp/hermes-install.sh --non-interactive --skip-computer-use
# himalaya v1.2.0 (the Hermes email skill expects v1; v3 is incompatible)
curl -fsSL -o /tmp/h.tgz https://github.com/pimalaya/himalaya/releases/download/v1.2.0/himalaya.x86_64-linux.tgz
mkdir -p /tmp/him && tar xzf /tmp/h.tgz -C /tmp/him && install -m 755 "$(find /tmp/him -type f -name himalaya | head -1)" /usr/local/bin/himalaya
# Kubernetes / IaC lab tools (OpsMentor)
K=$(curl -fsSL https://dl.k8s.io/release/stable.txt); curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/$K/bin/linux/amd64/kubectl"; chmod +x /usr/local/bin/kubectl
KV=$(curl -fsSL https://api.github.com/repos/kubernetes-sigs/kind/releases/latest | jq -r .tag_name); curl -fsSLo /usr/local/bin/kind "https://kind.sigs.k8s.io/dl/$KV/kind-linux-amd64"; chmod +x /usr/local/bin/kind
curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
TV=$(curl -fsSL https://checkpoint-api.hashicorp.com/v1/check/terraform | jq -r .current_version); curl -fsSLo /tmp/tf.zip "https://releases.hashicorp.com/terraform/${TV}/terraform_${TV}_linux_amd64.zip"; unzip -o -q /tmp/tf.zip -d /usr/local/bin
# Local speech-to-text for voice notes
python3 -c "import sys; sys.path.insert(0,'/root/.hermes/hermes-agent'); import pm; pm.sync_venv(['stt-whisper'], explicit=True)" || true
echo "done"
