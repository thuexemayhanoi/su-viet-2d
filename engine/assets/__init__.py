# -*- coding: utf-8 -*-
"""Tài sản dựng bằng tools/claude_build_assets.py: engine/assets/<loại>/<ID>.py.
Engine tự dùng khi có file; chưa có thì vẽ bằng rig mặc định."""
import importlib.util, os

_cache = {}
HERE = os.path.dirname(os.path.abspath(__file__))


def load(kind, iid):
    key = (kind, iid)
    if key not in _cache:
        p = os.path.join(HERE, kind, f"{iid}.py")
        mod = None
        if os.path.exists(p):
            spec = importlib.util.spec_from_file_location(f"asset_{kind}_{iid}", p)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        _cache[key] = mod
    return _cache[key]
