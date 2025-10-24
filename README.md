# Orca-Arc-Splitter
A G-code post-processor that expands `G2 / G3` arc moves into multiple `G1` linear segments, making it compatible with firmware that does not support arc commands.  
將 G-code 中的圓弧指令 `G2 / G3` 展開成多段 `G1` 直線，用於不支援圓弧插補的韌體或設備。

---

## ✨ Features | 功能特色

- ✅ Converts `G2 / G3` arc moves into many `G1` lines  
- ✅ Preserve Z movement & extrusion (supports X/Y/Z/E/F/I/J/P)  
- ✅ Works as OrcaSlicer post-processing script  
- ✅ Supports custom segment count (`--segments`)  
- ✅ Does not overwrite original G-code (outputs new file)  

- ✅ 將圓弧指令展開成直線  
- ✅ 正確保留 Z 高度與 E 挤出量  
- ✅ 可直接整合到 OrcaSlicer 後處理  
- ✅ 可自訂圓弧平滑度（segments）  
- ✅ 不覆蓋原始檔，會輸出新檔  

---

## 🖥️ Usage | 使用方式

### CLI Command | 指令模式

```sh
python main.py input.gcode --segments 100
