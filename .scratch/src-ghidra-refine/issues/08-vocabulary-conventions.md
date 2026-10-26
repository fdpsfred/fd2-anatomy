# 全域詞彙的寫法慣例與 header 組織

Type: grilling
Status: open
Blocked by: 02, 12

## Question

根據 runtime_char 試做的結果，定下全域詞彙的寫法：

- struct 欄位命名、bit flag 寫法（mask 巨集 vs bitfield；bitfield 對 Watcom 9.5a 佈局的風險）、陣列型欄位（如 `status_flags_block[5]`）要拆成具名欄位還是保留陣列 + 索引常數。
- 列舉值用 `enum` 還是 `#define`（Watcom 9.5a 下 enum 大小與存入 byte 欄位時的行為）。
- 畫面座標（`0xA????` VGA 位址）、文字 ID、buffer 大小等數值類常數的表達方式。
- header 怎麼組織：維持 `types.h` / `consts.h` 兩檔，還是依子系統拆分；Ghidra 端的型別 category 怎麼對應。
- 詞彙補充請求的格式與集中審核流程。
- 歸類紀錄的「常數種類」清單（全集裡每個立即數可歸入哪些類別）。清單只是選項；依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），每筆歸入哪一類由判斷者依 asm 決定。
- 歸類紀錄的格式：證據欄（腳本填：使用點、主體、反編譯器欄位解析、延伸路徑、位址來源）與決定欄（判斷者填：歸類、種類、依據的 asm 位置、判斷者）要分開，讓點名腳本能檢查決定欄不是腳本填的。試做的紀錄格式、類別清單、區塊範圍寫法與點名檢查項目見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 7 節，以它為起點定案；封閉事實清單新增的直接位址類別（第 6 節）要給一個事實類別名稱，點名要依位址來源的三個條件雙向檢查（符合條件的必須是這個類別、這個類別必須符合條件）。

試做已知必須處理的具體情況（細節見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md)）：

- byte 區塊內的隱藏 16 位元欄位（`runtime_char` +0x32 / +0x37 / +0x39 / +0x3E），以及這類未對齊 word 欄位在 `#pragma pack(1)` 下的宣告方式。
- 欄位選擇器：以欄位位移當參數傳遞的函式（`fd2_apply_item_stat_modifier_with_anim` 等），位移常數用 `offsetof` 還是具名常數。
- src/ 把結構指標全域宣告成 `uint32`（0x53BF7 角色樣板陣列、0x53C1B speaker 指標），改成具型別指標的規則。
- 欄位常數 enum 候選（flags、team、job_id、portrait_id、AI 模式）的命名與存放位置。
