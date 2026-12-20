# -*- coding: utf-8 -*-
"""Sinh bộ slide bảo vệ đồ án NT521 – nhóm 04 (PPTX 16:9).

Script này là lớp chuyển tiếp: bộ slide hiện hành được dựng bởi
`build_slides_v2.py` (thiết kế mới, chữ lớn, cùng tệp đầu ra
`NT521_Nhom04_Slide.pptx`). Giữ tên tệp cũ để lệnh build không đổi.
"""
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(HERE, "build_slides_v2.py"), run_name="__main__")
