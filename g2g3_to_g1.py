import re
import math
import sys
import os
import argparse

# OrcaSlicer 後處理會提供輸入/輸出路徑環境變數
parser = argparse.ArgumentParser(description="Post-process G-code for Z-shifting and extrusion adjustments.")
parser.add_argument("input_file", help="Path to the input G-code file")
args = parser.parse_args()
input_file = args.input_file
output_file = args.input_file  # 覆寫原檔案

if not input_file or not output_file:
    if len(sys.argv) >= 3:
        input_file = args.input_file
        output_file = args.input_file
    else:
        raise ValueError("No input/output G-code file provided!")

segments = 50  # 分段數，可改大一點讓圓更平滑
x0, y0, z0 = 0.0, 0.0, 0.0

# 先完整讀檔
with open(input_file, 'r', encoding='utf-8') as fin:
    all_lines = fin.readlines()

# 再寫檔，避免清空原檔
with open(output_file, 'w', encoding='utf-8') as fout:
    for line in all_lines:
        line = line.strip()
        if line.startswith("G2") or line.startswith("G3"):
            match = re.findall(r"([XYZEFIJP])([-+]?\d*\.?\d+)", line)
            coord = {m[0]: float(m[1]) for m in match}

            # 終點座標
            x1 = coord.get('X', None)
            y1 = coord.get('Y', None)
            z1 = coord.get('Z', z0)
            e1 = coord.get('E', 0)
            f = coord.get('F', 1500)
            I = coord.get('I', 0)
            J = coord.get('J', 0)
            P = int(coord.get('P', 1))

            # 計算圓心
            cx, cy = x0 + I, y0 + J
            r = math.hypot(x0 - cx, y0 - cy)

            # 如果有 X/Y 終點，產生弧線
            if x1 is not None and y1 is not None:
                theta0 = math.atan2(y0 - cy, x0 - cx)
                theta1 = math.atan2(y1 - cy, x1 - cx)
                # G3 逆時針，G2 順時針
                if line.startswith("G3"):
                    if theta1 <= theta0:
                        theta1 += 2 * math.pi
                else:
                    if theta1 >= theta0:
                        theta1 -= 2 * math.pi
                for i in range(1, segments + 1):
                    t = theta0 + (theta1 - theta0) * i / segments
                    x = cx + r * math.cos(t)
                    y = cy + r * math.sin(t)
                    z = z0 + (z1 - z0) * i / segments
                    e = e1 * i / segments
                    fout.write(f"G1 X{x:.3f} Y{y:.3f} Z{z:.3f} E{e:.5f} F{f}\n")
                x0, y0, z0 = x1, y1, z1
            else:
                # 沒有明確終點，使用原本 P 生成完整圓
                theta0 = math.atan2(y0 - cy, x0 - cx)
                theta1 = theta0 + 2 * math.pi * P if line.startswith("G3") else theta0 - 2 * math.pi * P
                for i in range(1, segments + 1):
                    t = theta0 + (theta1 - theta0) * i / segments
                    x = cx + r * math.cos(t)
                    y = cy + r * math.sin(t)
                    z = z0 + (z1 - z0) * i / segments
                    e = e1 * i / segments
                    fout.write(f"G1 X{x:.3f} Y{y:.3f} Z{z:.3f} E{e:.5f} F{f}\n")
                x0, y0, z0 = cx + r, cy, z1  # 更新起點到圓上起始點
        else:
            fout.write(line + "\n")
            # 更新座標
            match = re.findall(r"([XYZ])([-+]?\d*\.?\d+)", line)
            for m in match:
                if m[0] == 'X': x0 = float(m[1])
                if m[0] == 'Y': y0 = float(m[1])
                if m[0] == 'Z': z0 = float(m[1])
