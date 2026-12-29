#!/bin/zsh -l
# Local coding model for claude-local, reachable only on the tailnet.
# Unloads after 15 idle minutes, so the memory comes back; the next request reloads it.
dir=~/.config/local-coder
ip=$(tailscale ip -4) || exit 1
exec llama-server \
  -m ~/models/swift-qwen4-35b-a3b/IQ4_XS/Swift-Qwen4-35B-A3B-IQ4_XS-00001-of-00002.gguf --alias local-coder \
  --host "$ip" --port 8080 --api-key-file $dir/key \
  -c 65536 -np 1 -ngl 99 -fa on --jinja --cache-ram 2048 --metrics \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 \
  --sleep-idle-seconds 900 "$@" > $dir/server.log 2>&1
