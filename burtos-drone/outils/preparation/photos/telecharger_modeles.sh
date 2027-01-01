#!/bin/bash
# Télécharge les modèles utilisés pour préparer les photos (≈ 4 Go) dans $ATELIER/modeles
set -e; M=${ATELIER:-/tmp/atelier}/modeles; mkdir -p "$M"; cd "$M"
g(){ curl -sfL --create-dirs -o "$2" "https://huggingface.co/$1"; }
S=facebook/sam2.1-hiera-large/resolve/main; for f in model.safetensors config.json processor_config.json preprocessor_config.json; do g $S/$f sam2/$f; done
V=hustvl/vitmatte-base-composition-1k/resolve/main; for f in model.safetensors config.json preprocessor_config.json; do g $V/$f vitmatte/$f; done
P=depth-anything/Depth-Anything-V2-Small-hf/resolve/main; for f in model.safetensors config.json preprocessor_config.json; do g $P/$f depth/$f; done
g Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx lama_fp32.onnx
g Phips/4xNomos2_realplksr_dysample/resolve/main/4xNomos2_realplksr_dysample.safetensors nomos2plksr.safetensors
I=stable-diffusion-v1-5/stable-diffusion-inpainting/resolve/main
for f in model_index.json scheduler/scheduler_config.json tokenizer/merges.txt tokenizer/special_tokens_map.json tokenizer/tokenizer_config.json tokenizer/vocab.json text_encoder/config.json text_encoder/model.fp16.safetensors unet/config.json unet/diffusion_pytorch_model.fp16.safetensors vae/config.json vae/diffusion_pytorch_model.fp16.safetensors; do g $I/$f sd/$f; done
g latent-consistency/lcm-lora-sdv1-5/resolve/main/pytorch_lora_weights.safetensors lcm-lora.safetensors
