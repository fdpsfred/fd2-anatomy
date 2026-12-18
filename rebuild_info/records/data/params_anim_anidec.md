# params_anim_anidec
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `fd2_ani_decoder_set_target_buffer`（0x36C7D，`src/anim/anidec.c`）的參數。兩個種子 param:fd2_ani_decoder_set_target_buffer#0（0xFA00）與 #1（0xA0000）已由 base_screen_buffer 認領，寫成 `SCREEN_SIZE`、`SCREEN_BASE`（唯一呼叫點 0x2048A，`src/anim/anispell.c` 第 66 行已是這個寫法），所以本單位沒有候選紀錄、沒有新的常數或型別。

本單位處理的是別的單位交來的事項：三個參數的名稱。函式只把三個參數原樣存進三個相鄰的全域（0x36C80-0x36C95），參數名應與它存入的全域一致：

| 參數 | 存入 | 全域的用途（asm） | 現名 | 新名 |
| --- | --- | --- | --- | --- |
| 第 1 個（[EBP+8]，只讀低 16 bit） | 0x52760 `data_fd2_animation_ani_decoder_target_size` | 整個輸出區的 byte 數：0x36B96 以 MOVZX 讀出後當 `REP STOSD`＋`REP STOSB` 的總長度（0x36B9D-0x36BAF），0x36BB2、0x36BD9 同樣當複製與 RLE 解碼的總長度；唯一呼叫者傳 0xFA00（0x20485） | `width` | `size` |
| 第 2 個（[EBP+0xC]） | 0x52762 `data_fd2_animation_ani_decoder_dst_buf` | 像素輸出區的基底：0x36B9F 載入 EDI 後寫入 | `dst_buf` | 不改 |
| 第 3 個（[EBP+0x10]） | 0x52766 `data_fd2_animation_ani_decoder_palette_buf` | 色盤輸出區的基底：四個色盤處理函式只當寫入目的（0x36AF8、0x36B01、0x36B18、0x36B52）；呼叫者傳 0x2045B-0x20465 以 0x300 byte 配置的緩衝區（0x2047F `PUSH EBX`） | `src_buf` | `palette_buf` |

`width` 與實際不符（是總長度，不是寬度或列距）；`src_buf` 與實際相反（緩衝區只被寫入，從不被當成來源讀取）。新名與 object2_00052539 已改的全域名稱一致。

## 型別、長度、邊界與依據

- 參數型別不動：第 1 個 `uint16`（0x36C80 `MOV AX,word ptr [EBP+8]` 只讀低 16 bit，0x36C84 存 word），第 2、第 3 個 `uint32`（0x36C8A、0x36C92 讀 dword）。object2_00052539 把兩個全域改成 `uint8 *`，並決定參數型別不動、指定時轉型（`src/anim/anidec.c` 第 49、50 行），本單位沿用。
- 0xFA00 放得進 `uint16`，不會被截斷（見 base_screen_buffer「型別、長度、邊界與依據」）。
- 函式只有一個呼叫點 0x2048A（get_xrefs_to 0x36C7D 只有這一筆）。

## 後續事項

followups.tsv 沒有後續事項。別的單位交給本單位的事項：

- base_screen_buffer「交出的事項」（0x52760、參數名 `width`）：屬實。第 1 個參數是整個輸出區的 byte 數（0x36C80-0x36C84、0x36B96-0x36BAF）；全域已由 object2_00052539 改名為 `data_fd2_animation_ani_decoder_target_size`，參數名由本單位改成 `size`。`src/anim/anidec.c` 的函式標頭註解依 object2_00052539 的分工交第 36 張（見「交出的事項」）。
- object2_00052539「交出的事項」（第 1、第 3 個參數改名為 `size`、`palette_buf`，0x36C80-0x36C84、0x36C92-0x36C95）：屬實，採用。第 3 個參數存入的 0x52766 只被四個色盤處理函式當寫入目的（0x36AF8、0x36B01、0x36B18、0x36B52），呼叫者傳入 0x300 byte 的緩衝區（0x2045B-0x2047F）。
- object2_00052539「交出的事項」同一項的後半（第 1 階段紀錄 S:00036c80:R、S:00036c92:R 的說明引用舊全域名）：這兩筆是 `stack_param`，不在任何單位的候選中，本單位沒有認領的紀錄可改；改正 classify 紀錄的說明交給編排者（見「交出的事項」）。

## 重大翻案

- `fd2_ani_decoder_set_target_buffer` 的第 1 個參數名為「寬度」（width），其實是整個輸出區的 byte 數；第 3 個參數名為「來源緩衝區」（src_buf），其實是色盤的輸出位置。兩個參數改名為 `size`、`palette_buf`（0x36C80-0x36C84、0x36B96-0x36BAF、0x36C92-0x36C95、0x36AF8）。

## 交出的事項

- 給第 36 張（逐函式改寫），位置 `src/anim/anidec.c` 第 37-43 行 `fd2_ani_decoder_set_target_buffer` 的函式標頭（與 Ghidra plate 同文）：參數對應行仍寫 `width -> target_width`、`src_buf -> src_buf`，要改成 `size -> target_size`、`palette_buf -> palette_buf`；「Called once per frame」要改成每次播放一次（0x2048A）。本單位不改函式標頭，理由同 object2_00052539（不動 plate）。同檔另有三個列處理函式的標頭與區域變數仍用舊名：第 170 行 `fd2_ani_decoder_chunk_pixels_fill_byte`（0x36B8A，0x36B96 讀 0x52760）、第 185 行 `fd2_ani_decoder_chunk_pixels_copy_literal`（0x36BB2）、第 200 行 `fd2_ani_decoder_chunk_pixels_decode_rle`（0x36BCE，0x36BD9 讀 0x52760）寫「target_width bytes」，應改成「target_size bytes」；三個函式的區域變數 `width`（第 175、189、207 行）存的是同一個總長度，改名也一併交第 36 張。
- 給編排者，位置 `rebuild_info/records/classify/` 中七個函式的第 1 階段紀錄：說明仍以反引號引用舊全域名 `data_fd2_animation_ani_decoder_target_width`、`data_fd2_animation_ani_decoder_src_buf`，要改成新名 `data_fd2_animation_ani_decoder_target_size`、`data_fd2_animation_ani_decoder_palette_buf`。逐筆：`fd2_ani_decoder_set_target_buffer.tsv` S:00036c80:R（0x36C80）、S:00036c92:R（0x36C92）；`fd2_ani_decoder_chunk_palette_fill_byte.tsv` M:00036afe:W（0x36AFE）；`fd2_ani_decoder_chunk_palette_load_literal.tsv` M:00036b0c:W（0x36B0C）；`fd2_ani_decoder_chunk_palette_load_rle.tsv` M:00036b42:W（0x36B42）；`fd2_ani_decoder_chunk_palette_load_run_pairs.tsv` M:00036b7d:W（0x36B7D）；`fd2_ani_decoder_chunk_pixels_copy_literal.tsv` M:00036bc4:R（0x36BC4）；`fd2_ani_decoder_chunk_pixels_fill_byte.tsv` M:00036ba8:W（0x36BA8）。這些紀錄不在本單位的候選中，本單位不能改。
- 給編排者，位置 `tools/src_refine/data/src_info.json` 與 `tools/data_emit/data/data_routing.json`：仍以舊全域名 `data_fd2_animation_ani_decoder_target_width`、`data_fd2_animation_ani_decoder_src_buf` 作為鍵與說明（0x52760、0x52766），是否要隨 object2_00052539 的改名更新由編排者決定。

## 套用

1. `src/include/anim.h`，`/* ---- src/anim/anidec.c ---- */` 底下的宣告：
   - 換前：`void fd2_ani_decoder_set_target_buffer(uint16 width, uint32 dst_buf, uint32 src_buf);`
   - 換後：`void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf, uint32 palette_buf);`
2. `src/anim/anidec.c`，函式定義（第 45-51 行）：
   - 換前：
     ```
     void fd2_ani_decoder_set_target_buffer(uint16 width, uint32 dst_buf,
                                             uint32 src_buf)
     {
         data_fd2_animation_ani_decoder_target_size = width;
         data_fd2_animation_ani_decoder_dst_buf = (uint8 *)dst_buf;
         data_fd2_animation_ani_decoder_palette_buf = (uint8 *)src_buf;
     }
     ```
   - 換後：
     ```
     void fd2_ani_decoder_set_target_buffer(uint16 size, uint32 dst_buf,
                                             uint32 palette_buf)
     {
         data_fd2_animation_ani_decoder_target_size = size;
         data_fd2_animation_ani_decoder_dst_buf = (uint8 *)dst_buf;
         data_fd2_animation_ani_decoder_palette_buf = (uint8 *)palette_buf;
     }
     ```
   - 函式標頭註解（第 34-44 行）不改（見「交出的事項」）。
3. `src/table/anitab.c`，`data_fd2_animation_ani_decoder_frame_dispatch_table`（0x5276A，第 443 行）上方的註解（第 417 行），只換這一行中的那一段：
   - 換前：` * and the target-width/dst/src triple set by fd2_ani_decoder_set_target_buffer`
   - 換後：` * and the target-size/dst/palette triple set by fd2_ani_decoder_set_target_buffer`
   - 依據：0x36C84 把第 1 個參數存進 0x52760，0x36B96、0x36BB2、0x36BD9 讀它當總長度；0x36C95 把第 3 個參數存進 0x52766，它只在 0x36AF8、0x36B01、0x36B18、0x36B52 當寫入基底。第 418 行與這段註解其他文字不改。
4. 呼叫處 `src/anim/anispell.c` 第 66 行不改；tests/ 沒有引用參數名（`tests/func_io/ani_decode.md`、`tests/timing/ani_decode.md` 只以位置傳值），不改。
5. FD2.EXE 預期不變（只改參數名與註解）。

### 手動

- Ghidra `fd2_ani_decoder_set_target_buffer`（0x36C7D）：參數 `width`（ordinal 0，Stack[0x4]:2，型別 ushort）改名為 `size`；參數 `src_buf`（ordinal 2，Stack[0xc]:4，型別 uint）改名為 `palette_buf`；`dst_buf` 與三個參數的型別、storage 不動。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
