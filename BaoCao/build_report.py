# -*- coding: utf-8 -*-
"""Lắp ráp báo cáo NT521 nhóm 04 từ các phần và lưu DOCX."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from report_lib import Report
import report_part1 as P1
import report_part2 as P2
import report_part3 as P3
import report_part4 as P4


def main():
    R = Report()
    P1.cover(R)
    P1.abstract(R)
    P1.chapter1(R)
    P1.chapter2(R)
    P2.chapter3(R)
    P3.chapter4(R)
    P4.chapter5(R)
    P4.chapter6(R)
    P4.references(R)
    P4.appendices(R)
    out = R.save()
    print("Saved:", out)
    print("Figures:", R.fig_no, "| Tables:", R.tab_no)


if __name__ == "__main__":
    main()
