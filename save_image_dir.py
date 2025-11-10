# save_image_dir.py
import os
import folder_paths
from PIL import Image, ImageOps
from PIL.PngImagePlugin import PngInfo
import numpy as np
import torch
import json
from aiohttp import web
from server import PromptServer

class SaveImageDir:
    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"
        self.compress_level = 4

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "filename_prefix": ("STRING", {"default": "ComfyUI"}),
                "use_custom_subfolder": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "subfolder": ("STRING", {"default": "", "placeholder": "e.g. project/run1"}),
                # ⚠️ 完全删除 subfolder_picker！不再通过 Python 定义
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO"
            }
        }

    RETURN_TYPES = ()
    FUNCTION = "save_images"
    OUTPUT_NODE = True
    CATEGORY = "image/owlv"

    def _resolve_subfolder(self, path):
        if not path:
            return ""
        path = path.strip().replace("\\", "/")
        if os.path.isabs(path):
            raise ValueError("[OwlV] Only relative paths under 'output' are allowed.")
        parts = []
        for part in path.split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                raise ValueError("[OwlV] '..' is not allowed.")
            parts.append(part)
        return "/".join(parts)

    def save_images(
        self,
        images,
        filename_prefix="ComfyUI",
        use_custom_subfolder=False,
        subfolder="",
        prompt=None,
        extra_pnginfo=None,
    ):
        rel_subfolder = ""

        if use_custom_subfolder:
            manual = (subfolder or "").strip()
            # 注意：这里不再接收 subfolder_picker 参数
            if manual:
                rel_subfolder = self._resolve_subfolder(manual)
            else:
                rel_subfolder = ""
        # else: use default output root

        full_output_folder = os.path.join(self.output_dir, rel_subfolder) if rel_subfolder else self.output_dir
        os.makedirs(full_output_folder, exist_ok=True)

        counter = 1
        for image in images:
            i = 255. * image.cpu().numpy()
            img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
            metadata = None
            if not getattr(torch, '_DISABLE_METADATA', False):
                metadata = PngInfo()
                if prompt is not None:
                    metadata.add_text("prompt", json.dumps(prompt))
                if extra_pnginfo is not None:
                    for x in extra_pnginfo:
                        metadata.add_text(x, json.dumps(extra_pnginfo[x]))

            file = f"{filename_prefix}_{counter:05}.png"
            img.save(os.path.join(full_output_folder, file), pnginfo=metadata, compress_level=self.compress_level)
            counter += 1

        return ()

# ================================
# API: 获取子文件夹列表
# ================================

def get_output_subfolders_dynamic():
    choices = [""]
    root = folder_paths.get_output_directory()
    if os.path.isdir(root):
        for current_root, dirs, _ in os.walk(root):
            rel = os.path.relpath(current_root, root)
            if rel != ".":
                choices.append(rel.replace("\\", "/"))
            for d in dirs:
                full_path = os.path.join(current_root, d)
                rel_path = os.path.relpath(full_path, root)
                choices.append(rel_path.replace("\\", "/"))
    return sorted(set(choices))

@PromptServer.instance.routes.get("/owlv/list_subfolders")
async def list_subfolders_handler(request):
    try:
        folders = get_output_subfolders_dynamic()
        return web.json_response({"folders": folders})
    except Exception as e:
        print(f"[OwlV] Error in list_subfolders: {e}")
        return web.json_response({"error": str(e)}, status=500)

NODE_CLASS_MAPPINGS = {"SaveImageDir": SaveImageDir}
NODE_DISPLAY_NAME_MAPPINGS = {"SaveImageDir": "Save Image (Dir) 🦉| OwlV"}