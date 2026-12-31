# 影音雙軌診斷器（av-inspector）

免安裝、影片**不上傳伺服器**，全程在瀏覽器本機把「**聲音波形／三頻段能量**」與「**畫面動作／震動軌跡**」雙軌對齊，產出可點擊跳轉、可匯出／列印 PDF 的互動式時間軸報告。

## 線上使用
- **Web App（免安裝直接開）**：https://steve19860004.github.io/av-inspector/
- **圖文教學網頁**：https://steve19860004.github.io/timeline-macrodroid-guide/avprobe.html

## 兩種內建模式
1. **🛠️ 冷氣／機械「異音＋畫面」診斷**
   - 分析低頻（`40–180 Hz` 共振／減震墊／鐵架）、中頻（`180–1200 Hz` 風鼓／軸承）、高頻／突波（`1200–6000 Hz` 金屬敲擊／擦碰／閥件切換）。
   - 自動對齊該秒畫面與震動量，並附上現場參考檢查清單。
2. **🎬 施工／運動／教學「動作＋聲音自動拆解」**
   - 偵測畫面位移與工具敲擊聲峰值，自動切分關鍵動作段落（Action Beats）與縮圖卡片。
   - 支援 `0.25x / 0.5x` 慢動作回放與一鍵列印／存 PDF。

## 本機離線 CLI（選用）
僅使用 `opencv-python`、`numpy`、`scipy`、`Pillow`：

```bash
python av_analyzer.py input.mp4 --wav audio.wav --out av_report
```

會輸出 `report.json` 與 `contact_sheet.png`（關鍵事件縮圖網格）。

## 誠實限制
- 瀏覽器版提供時間軸異常標記與簡易頻段分類，不等同專業振動儀或原廠故障代碼。
- 極低音量或高環境噪音影片建議搭配手機貼近音源錄製 10–15 秒。
