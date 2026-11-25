# 44: 素材轉換工具

Status: ready-for-agent
Blocked by: (none)

## What to build

刪減與未用條目的素材全部從原版遊戲檔產生（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節）。這張票做轉換工具本身，不依賴條目，可以先做；依條目產生素材並檢查引用在[第 70 張](70-cut-content-media-and-references.md)。現有的解碼器只輸出 PGM 與 PPM，`fdmus_xmi_extractor.py` 只抽出 XMI；PNG 輸出、XMI 轉標準 MIDI、取樣音效轉 WAV 三者都要新做。

## Acceptance criteria

- [ ] 三種轉換：圖存 PNG、音樂轉標準 MIDI、取樣音效存 WAV；同一輸入重複產生逐 byte 相同（輸出不含時間戳等會變的內容）
- [ ] 每種轉換以 `fd2_game_files/` 的真實檔案測試，並有獨立的正確性檢查：PNG 解回的像素與調色盤等於解碼器的輸出；MIDI 的事件序列與 XMI 逐事件對應（時間換算的規則寫明）；WAV 的取樣資料等於遊戲檔中的原始取樣
- [ ] 轉換只用 Python 套件或自己寫的程式，不依賴另外安裝的外部程式
- [ ] 工具與測試放在 `tools/media_convert/`，中間產物寫到 `workspace/media_convert/`；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
