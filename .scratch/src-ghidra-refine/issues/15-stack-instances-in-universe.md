# 堆疊上的結構與陣列實體是否收進全集

Type: grilling
Status: open
Blocked by: (none)

## Question

[終點與基本原則](01-destination-and-principles.md) 把全集定義為「非堆疊記憶體存取 + 立即數運算元」，[全集補上 LEA 位移與其他漏收的指令常數](14-universe-lea-and-uncovered-constants.md) 依這個定義補上了非堆疊的 `LEA` 位移。但普查發現，遊戲資料結構也會放在堆疊上，它的欄位在擁有者函式裡以 ESP 位移存取，完全不在全集內：

- 實例：`fd2_execute_combat_hit_cinematic` 以 `LEA EAX,[ESP+0x18]`（0x294B5）把堆疊上 6 個 dword 的結構位址傳給 `fd2_calculate_combat_hit_outcome`，之後以 `CMP dword ptr [ESP+0x28],0`（0x294DA，結構 +0x10）讀欄位、以 `[ESP+0x18]` 起寫欄位（0x294F8–）。callee 端經 ESI 的寫入在全集內，呼叫端的讀寫不在。
- 規模：堆疊記憶體運算元的位移 3975 筆、取堆疊位址的 `LEA` 195 筆（61 個函式），其中 130 筆把位址傳給 callee（目標清單、法術清單、掉落物紀錄、設定對話框、`int386` 暫存器結構、`sprintf` 緩衝區等）。
- 另一個已知的指令層限制：經暫存器複製的堆疊指標（`MOV EDI,ESP` 後 `MOVSD.REP`，0x16F71）會被當成非堆疊存取收進全集。

要決定：

- 全集要不要收堆疊的位移，收的話範圍是全部（3975 + 195 筆），還是只收「位址被取走或以索引存取」的堆疊實體；不收的話，堆疊實體的欄位引用在哪個階段、由誰保證完整（例如逐函式 asm review 時判斷者逐一確認）。
- 這個決定對 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 4 項（+0x3C／+0x4E 的所有引用）的影響：目前沒有看到 runtime_char 的堆疊實體（沒有堆疊位址被傳給 `memmove`，也沒有 0x50 bytes 複製到堆疊），但這不是窮盡的檢查。
- 若改動全集定義，第 01 張的「完整性保證」要怎麼改寫。
