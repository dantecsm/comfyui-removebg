import io
import os
import zipfile

import numpy as np
import requests
import torch
from PIL import Image

SIZE_MAP = {
    "Automatic": "auto",
    "Preview Size": "small",
    "Full Size": "50MP",
}

SHADOW_TYPE_MAP = {
    "AutoDetect": "drop",
    "Car": "car",
    "3D": "3d",
    "Drop": "drop",
}

SHADOW_OPTIONS = ["Off", "AutoDetect", "Car", "3D", "Drop"]
SIZE_OPTIONS = list(SIZE_MAP.keys())

_save_counter = 0


class RemoveBG:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "api_key": ("STRING", {"default": ""}),
                "size": (SIZE_OPTIONS, {"default": "Automatic"}),
                "shadow_type": (SHADOW_OPTIONS, {"default": "Off"}),
            }
        }

    RETURN_TYPES = ("IMAGE", "MASK", "IMAGE")
    RETURN_NAMES = ("IMAGE", "MASK", "MASK_PREVIEW")
    FUNCTION = "remove_bg"
    CATEGORY = "image/removebg"

    def remove_bg(self, image, api_key, size, shadow_type):
        arr = image.cpu().numpy().squeeze() * 255.0
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        pil_img = Image.fromarray(arr)

        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        img_bytes = buf.getvalue()

        data = {"size": SIZE_MAP[size], "format": "zip"}
        if shadow_type != "Off":
            data["shadow_type"] = SHADOW_TYPE_MAP[shadow_type]
            data["shadow_opacity"] = "60"

        try:
            response = requests.post(
                "https://api.remove.bg/v1.0/removebg",
                files={"image_file": ("image.png", img_bytes, "image/png")},
                data=data,
                headers={"X-API-Key": api_key},
                timeout=60,
            )
            response.raise_for_status()
        except requests.RequestException as e:
            raise Exception(f"RemoveBG API 请求失败: {e}")

        try:
            with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
                with Image.open(zf.open("color.jpg")) as color_pil:
                    color_pil = color_pil.convert("RGB")
                with Image.open(zf.open("alpha.png")) as alpha_pil:
                    alpha_pil = alpha_pil.convert("L")
        except Exception as e:
            raise Exception(f"解包 RemoveBG 响应失败: {e}")

        color_arr = np.array(color_pil).astype(np.float32) / 255.0
        color_tensor = torch.from_numpy(color_arr).unsqueeze(0)

        alpha_arr = np.array(alpha_pil).astype(np.float32) / 255.0
        alpha_tensor = torch.from_numpy(alpha_arr).unsqueeze(0)

        mask_preview_arr = np.stack([alpha_arr] * 3, axis=-1)
        mask_preview_tensor = torch.from_numpy(mask_preview_arr).unsqueeze(0)

        return (color_tensor, alpha_tensor, mask_preview_tensor)


class SaveTransparentPNG:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "masks": ("MASK",),
            }
        }

    RETURN_TYPES = ()
    FUNCTION = "save"
    OUTPUT_NODE = True
    CATEGORY = "image/removebg"

    def save(self, images, masks):
        import folder_paths

        output_dir = folder_paths.get_output_directory()
        results = []

        for i in range(images.shape[0]):
            img = images[i].cpu().numpy()  # [H, W, 3], [0,1]
            mask = masks[i].cpu().numpy()  # [H, W], [0,1]

            img_255 = np.clip(img * 255, 0, 255).astype(np.uint8)
            mask_255 = np.clip(mask * 255, 0, 255).astype(np.uint8)

            rgba = np.dstack((img_255, mask_255))
            pil = Image.fromarray(rgba, "RGBA")

            global _save_counter
            _save_counter += 1
            filename = f"RemoveBG_{_save_counter:05d}.png"
            pil.save(os.path.join(output_dir, filename))

            results.append({
                "filename": filename,
                "subfolder": "",
                "type": "output",
            })

        return {"ui": {"images": results}}
