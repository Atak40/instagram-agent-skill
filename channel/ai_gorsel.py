import sys, time, torch
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
torch.set_num_threads(4)
base = "stabilityai/stable-diffusion-xl-base-1.0"
from diffusers import UNet2DConditionModel
DT = torch.bfloat16
unet = UNet2DConditionModel.from_config(base, subfolder="unet").to(DT)
unet.load_state_dict(load_file(hf_hub_download("ByteDance/SDXL-Lightning", "sdxl_lightning_4step_unet.safetensors")))
unet = unet.to(DT)
pipe = StableDiffusionXLPipeline.from_pretrained(base, unet=unet, torch_dtype=DT, variant="fp16", use_safetensors=True)
pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
import json
jobs = json.load(open(sys.argv[1]))
for j in jobs:
    t = time.time()
    g = torch.Generator().manual_seed(j.get("seed", 1))
    im = pipe(j["prompt"], negative_prompt=None, num_inference_steps=4, guidance_scale=0, width=j.get("w", 768), height=j.get("h", 1344), generator=g).images[0]
    im.save(j["out"]); print("✓", j["out"], round(time.time() - t), "sn", flush=True)
