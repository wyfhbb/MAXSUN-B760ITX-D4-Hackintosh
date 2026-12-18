#!/bin/bash
set -eu
cd "$(dirname "$0")"
echo '首次安装请准备有线网卡的 MAC 地址。已有三码请退出，按 README 中的 --reuse 复用。'
read -r -p '按回车生成新身份，按 Ctrl+C 退出。'
python3 build.py --new
