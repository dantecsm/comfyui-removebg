from .removebg_node import RemoveBG, SaveTransparentPNG

NODE_CLASS_MAPPINGS = {
    "RemoveBG": RemoveBG,
    "SaveTransparentPNG": SaveTransparentPNG,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "RemoveBG": "RemoveBG 抠图",
    "SaveTransparentPNG": "保存透明 PNG",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
