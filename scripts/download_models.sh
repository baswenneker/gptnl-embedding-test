#!/usr/bin/env bash
# Download every embedding model of the benchmark into ./models (gitignored).
# Each repo gets its own directory: models/<org>__<name>.
# Safe to re-run: files that are already complete are skipped.
set -euo pipefail

cd "$(dirname "$0")/.."

# Alternative weight formats and images that the benchmark never loads.
COMMON_EXCLUDES=(
  "onnx/*" "openvino/*" "*.onnx" "*.onnx_data" "*.h5" "*.ot" "*.msgpack"
  "images/*" "imgs/*" "*.png" "*.jpg"
)

MODELS=(
  # Models under test (all published seeds are included)
  "GPT-NL/GPT-NL-fine-tuned-multilingual-e5-small-beta-release"
  "GPT-NL/GPT-NL-fine-tuned-RobBERT-2026-beta-release"
  # Base and reference models named in the GPT-NL model cards
  "intfloat/multilingual-e5-small"
  "pdelobelle/robbert-2026-retrieval"
  "clips/e5-small-trm-nl"
  # Widely used multilingual open source models
  "BAAI/bge-m3"
  "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
  "Alibaba-NLP/gte-multilingual-base"
  "intfloat/multilingual-e5-large"
  "Snowflake/snowflake-arctic-embed-l-v2.0"
  "Qwen/Qwen3-Embedding-0.6B"
)

for repo in "${MODELS[@]}"; do
  excludes=("${COMMON_EXCLUDES[@]}")
  # bge-m3 ships no safetensors file, so it needs pytorch_model.bin.
  if [[ "$repo" != "BAAI/bge-m3" ]]; then
    excludes+=("pytorch_model.bin")
  fi

  args=()
  for pattern in "${excludes[@]}"; do
    args+=(--exclude "$pattern")
  done

  target="models/${repo//\//__}"
  echo "==> $repo -> $target"
  uvx --from huggingface_hub hf download "$repo" --local-dir "$target" --quiet "${args[@]}"
done

echo "==> done"
du -sh models
