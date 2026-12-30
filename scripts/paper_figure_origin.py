#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""paper_figure_origin.py — 兼容入口（2026-12-23 迁移后）

真正的实现已迁到：../origin使用/paper_figure_origin.py
本文件只做转发，保留旧路径 scripts/paper_figure_origin.py 的调用不失效。
新代码请直接调用 origin使用/paper_figure_origin.py。
"""
import os, sys, runpy

_new = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "origin使用", "paper_figure_origin.py"))
if not os.path.isfile(_new):
    raise SystemExit("找不到迁移后的实现: " + _new)
sys.argv[0] = _new
runpy.run_path(_new, run_name="__main__")
