# 立即數全集歸類試做

Type: prototype
Status: open
Blocked by: (none)

## Question

立即數全集 17489 筆中，堆疊調整、`__CHK` 堆疊大小、位移量、位址可以機械排除，但約 1 萬筆「其他數值」（函式引數如 `PUSH 0x1c8`、比較值、寫入全域的值等）還沒有可規模化的歸類法；資料流連到 `runtime_char` 欄位的只有 283 筆（見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md)）。回答：

- 位址判定改用 LE fixup 表（Ghidra relocation）是否能精確分出「位址」與「數值」，筆數多少。
- 「其他數值」能否以使用點分組歸類：同一被呼叫函式的同一參數位置（例如 blit pitch 0x1C8）、同一全域的寫入值、同一欄位的比較值。分組後要人工決策的組數有多少、每組成本多高。
- 欄位連結的資料流目前只追到 LOAD 後幾步；延伸到暫存器傳遞、函式參數、回傳值後，能多涵蓋多少。
- 哪些立即數應歸為「單純數值」（不需要具名常數），判準是什麼，能否機械套用。

產出量測數字與一份候選常數種類清單，供 [全域詞彙的寫法慣例與 header 組織](08-vocabulary-conventions.md) 定案。
