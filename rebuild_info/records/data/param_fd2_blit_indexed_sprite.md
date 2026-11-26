# param_fd2_blit_indexed_sprite
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_blit_indexed_sprite`（0x2935B）取第 1 個參數（`anim_sheet`）的第（第 2 個參數）個畫格，把畫格資料塊 +0x09 起的 RLE 圖像連同 `draw_x`、`draw_y` 交給 `fd2_rle_blit_sprite`（0x4E63D）；第 3、4、5 個參數原樣轉成 `fd2_rle_blit_sprite` 的第 4、5、6 個參數（0x29381-0x29393 三次 `PUSH dword ptr [ESP+0x18]`）。本單位的必要候選是各呼叫端推入的立即數，分成四種：

1. **第 5 個參數 0xFFFFFFFF（83 筆）：原色複製模式。** `fd2_rle_blit_sprite` 在 0x4E676-0x4E67C 以 32 位元比較 `CMP EAX,-0x1`／`JZ 0x4E68C`：相等時走原色路徑（0x4E68C-0x4E6FA，命令 byte 的填色與逐字複製都寫入來源 byte 本身）；不相等時看低 16 位元，`CMP AX,0xff`／`JA 0x4E772` 大於 0xFF 走疊色（0x4E772 起 `ADD AL,BH`／`AND AL,0x7`／`ADD AL,BL`），否則走剪影（0x4E688 `MOV AH,AL`，每個不透明像素都寫成同一個 byte）。所以這個參數是「編碼過的調色操作」：−1 是唯一的固定值，另外兩種模式的值由色彩基底、旋轉量或填色 byte 組成，沒有固定的集合。本設計在 `src/include/gfx.h` 新增只有一個成員的 `enum rle_palette_op`：`RLE_PALETTE_OP_PASSTHROUGH = -1`。另外兩種模式的值不訂常數（它們在呼叫端是變數或計算值，例如 `fd2_execute_combat_hit_cinematic` 的 `sprite_palette_color`，0x297F3 `PUSH dword ptr [ESP+0x74]`）。
2. **第 4 個參數 0x190（6 筆）：命中震動版面的列距。** `fd2_execute_combat_hit_cinematic`（0x2939D）的每個子畫格把 0x1F400 的合成區（0x2951C 以 0x1F400 清除）當成列距 0x190 的版面：先把 320×200 的畫面以列距 0x140 複製到合成區 +0x3EA8、列距 0x190（0x29A62-0x29A91 `fd2_blit_rectangle`），在同一個位置以列距 0x190 畫攻擊方與防守方（0x297DB-0x297EB、0x297F3-0x29831、0x2983F-0x2984C、0x29AAF-0x29ABF、0x29AC7-0x29B05、0x29B17-0x29B22），防守方的位址再加上震動表的橫向位移與「縱向位移 × 0x190」（0x2980F-0x2981E、0x29AE3-0x29AF2），最後把同一個位置的 320×200 以列距 0x190 複製回 0xA0000（0x29854-0x2987A）。0x3EA8 = 0x28 × 0x190 + 0x28，所以畫面放在第 0x28 列第 0x28 欄，0x190 = 0x140 + 2 × 0x28，左右各留 0x28 欄；0x1F400 / 0x190 = 320 列，上方留 0x28 列、下方留 80 列。本設計在 `src/include/gfx.h` 新增 `enum hit_shake_area_geometry`：`HIT_SHAKE_AREA_MARGIN = 0x28`、`HIT_SHAKE_AREA_PITCH = SCREEN_WIDTH + 2 * HIT_SHAKE_AREA_MARGIN`（0x190）、`HIT_SHAKE_AREA_SCREEN_OFFSET = HIT_SHAKE_AREA_MARGIN * HIT_SHAKE_AREA_PITCH + HIT_SHAKE_AREA_MARGIN`（0x3EA8）。本單位的 6 筆寫 `HIT_SHAKE_AREA_PITCH`；`HIT_SHAKE_AREA_SCREEN_OFFSET` 與同一個函式裡其他的 0x190 由持有那些紀錄的單位採用（見「交出的事項」）。邊界留給震動位移與畫格偏移、使畫到畫面外的像素不會繞到另一側的用途是推論：震動表的位移最大是橫向 18、縱向 10（0x5255F、0x52577 的值，讀取在 0x2980F、0x29A4A），都小於 0x28，但沒有 asm 直接說明邊界的目的。
3. **第 2 個參數 0xF（2 筆）與 0x4（1 筆）：畫格索引，保留字面。** 0xF 在 `fd2_tick_summon_spell_animation_state`（0x266BF、0x266DE），0x4 在 `fd2_tick_summon_anim_variant_c_5slot_radial`（0x270A5）；兩者都是傳入的法術效果精靈表（處理函式的第 2 個參數，0x2AAD3-0x2AAE8 由 fd2_play_spell_cast_sequence 依法術從 FDOTHER.DAT 載入）的畫格編號。同一個函式也把 0xF、0x10、4 等畫格編號寫進自己的畫格狀態（0x265FA、0x26667、0x26731、0x27120），畫格的內容從程式碼看不出來，名稱只能重述數字；比照 `param_fd2_play_sfx_with_handle` 對專用音效庫索引的做法保留字面。
4. **第 3 個參數 0xABCE4（1 筆）：VGA 畫面上的像素位址。** `fd2_chapter_event_handler_3d__ch26_wode_recruit` 在 0x357A7-0x357B5 把 FDOTHER.DAT 第 0x2D 項（0x35790-0x35799 載入）的 0x3B 個畫格（0x357C8 `CMP EBX,0x3b`）依序畫到 0xABCE4、列距 0x140。0xABCE4 − 0xA0000 = 0xBCE4 = 0x97 × 0x140 + 0x24，依 `base_screen_buffer` 的規則寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97)`（第 36 欄第 151 列；畫格自己的 `draw_x`、`draw_y` 再加在這個原點上，0x2937A-0x2937D）。

## 型別、長度、邊界與依據

- `RLE_PALETTE_OP_PASSTHROUGH` 寫成 −1：C 的 enum 常數必須能以 int 表示。呼叫端全部以 `PUSH -0x1`（`6A FF`，符號擴展成 dword）推入，傳給 `uint32 palette_op` 時轉成 0xFFFFFFFF，產生的指令與現在的字面值 −1 相同。`fd2_rle_blit_sprite` 的比較（0x4E679 `CMP EAX,-0x1`）是相等比較，不涉及號性。
- `palette_op` 參數（`fd2_blit_indexed_sprite`、`fd2_rle_blit_sprite`）維持 `uint32`，不加 `/* enum rle_palette_op */` 註明：它大多數時候帶的是疊色或剪影模式的編碼值，不是 enum 的成員；註明之後 Ghidra 會把那些編碼值顯示成不相干的數字。enum 只提供常數名，沒有被註明的儲存位置，Ghidra 端由腳本以放得下的最小大小建立在 `/fd2/gfx`。
- `enum hit_shake_area_geometry` 的三個常數只當引數與位址運算的加數，沒有任何比較，不涉及有號比較的轉型規則。常數運算式由編譯器摺成立即數 0x28、0x190、0x3EA8，`PUSH 0x190`（`68 90 01 00 00`）不變。
- `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97)` 的引數全是常數，摺成 0xABCE4，`PUSH 0xabce4` 不變。
- 畫格索引 0xF、0x4：以 `PUSH imm8` 推入，`fd2_blit_indexed_sprite` 在 0x29366-0x2936A 以 32 位元讀出後 `SHL EAX,0x2`，不檢查上限。
- 本單位沒有全域、沒有 struct，所以沒有「全域型別」一節。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已 commit 的其他設計紀錄的「交出的事項」中與本單位有關的兩項：

1. `rebuild_info/records/data/base_composite_area.md`「交出的事項」（持有 `fd2_execute_combat_hit_cinematic` 紀錄的單位，0x297DD、0x297F7、0x29803、0x29841、0x2985E-0x2986A、0x29A78-0x29A84、0x29AB1、0x29ACB-0x29AD7、0x29B19）：結論是成立。命中震動畫格把合成區當成列距 0x190 的版面，畫面在 +0x3EA8（第 0x28 列第 0x28 欄），讀過 0x29A62-0x29A91、0x297DB-0x29831、0x2983F-0x2987A、0x29AAF-0x29B22 核對。本單位持有其中 0x297DD、0x297F7、0x29841、0x29AB1、0x29ACB、0x29B19 的 6 筆，寫成 `HIT_SHAKE_AREA_PITCH`；同時訂出 `HIT_SHAKE_AREA_SCREEN_OFFSET`（0x3EA8），其餘位址的 0x190 與 0x3EA8 交給持有它們的單位採用（見「交出的事項」）。「邊界 0x28 的用途」仍是推論。
2. `rebuild_info/records/data/consts_figani_resource.md`「交出的事項」（持有 fd2_blit_indexed_sprite 其餘呼叫者紀錄的單位，0x2935B）：第 1 個參數是 `anim_sheet`。本單位的候選沒有第 1 個參數的立即數，也沒有直接讀精靈表檔頭或資料塊的指令（`fd2_blit_indexed_sprite` 本身的 0x29375、0x2937A、0x2937D 由 rest_gfx_blitspr 持有），所以本單位沒有要沿用或補充的欄位名稱。

另外 `rebuild_info/records/data/base_screen_buffer.md`「交出的事項」要求持有合成畫面位址紀錄的單位以 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)` 表示；本單位的 0x357AE（0xABCE4）照這個規則寫（設計第 4 項）。

## 重大翻案

無

## 交出的事項

- 給 `param_fd2_rle_blit_sprite`：`fd2_rle_blit_sprite` 第 6 個參數的 0xFFFFFFFF（例如本函式的比較 I:0004e679:1，0x4E679；呼叫端 0x29CA8、0x29D22、0x1689D 等）是同一個原色複製模式，沿用本紀錄的 `RLE_PALETTE_OP_PASSTHROUGH`；0x4E679 的比較寫成 `palette_op == (uint32)RLE_PALETTE_OP_PASSTHROUGH`。依據：0004e676-0004e67c。
- 給 `rest_anim_anicine`：`fd2_execute_combat_hit_cinematic` 的區域變數 `sprite_palette_color` 的初值與每個子畫格結束時的恢復值 0xFFFFFFFF（I:000293e8:1，0x293E8；I:00029a26:1，0x29A26）是交給 fd2_blit_indexed_sprite 第 5 個參數的原色複製模式（0x297F3 推入），寫成 `RLE_PALETTE_OP_PASSTHROUGH`。依據：000293e8, 00029a26, 000297f3。
- 給 `params_anim_anicine`：`fd2_execute_combat_hit_cinematic` 中加到合成區基底上的 0x3EA8（I:00029803:1 等，0x29803、0x2986A、0x29A84、0x29AD7）寫成 `HIT_SHAKE_AREA_SCREEN_OFFSET`；防守方縱向位移乘的 0x190（I:00029813:2，0x29813；I:00029ae7:2，0x29AE7，src/anim/anicine.c 第 945、961 行的 `defender_y_offset * 400`）寫成 `HIT_SHAKE_AREA_PITCH`。依據：00029803, 0002986a, 00029a84, 00029ad7, 00029813, 00029ae7。
- 給 `param_fd2_blit_rectangle`：`fd2_execute_combat_hit_cinematic` 中 `fd2_blit_rectangle` 的列距 0x190（I:00029a78:0，0x29A78 目的列距；I:0002985e:0，0x2985E 來源列距；src/anim/anicine.c 第 936、969 行）寫成 `HIT_SHAKE_AREA_PITCH`。依據：00029a78, 0002985e。

## 套用

src/ 修改（只換常數名與加宣告，FD2.EXE 應逐 byte 不變）：

1. `src/include/gfx.h`：在 `enum composite_area_geometry { ... };` 之後、`/* Combat panel HP bar.` 那段註解之前加入：

```c
/* Combat hit shake layout. fd2_execute_combat_hit_cinematic reuses the
 * COMPOSITE_AREA_SIZE composite buffer with rows HIT_SHAKE_AREA_PITCH bytes
 * apart. Each sub-frame copies the 320x200 frame to
 * HIT_SHAKE_AREA_SCREEN_OFFSET (column and row HIT_SHAKE_AREA_MARGIN), draws
 * the attacker there and the defender displaced by the shake tables, and
 * copies the 320x200 window at the same offset back to the screen. The
 * window has HIT_SHAKE_AREA_MARGIN spare columns on each side and
 * HIT_SHAKE_AREA_MARGIN spare rows above it. */
enum hit_shake_area_geometry {
    HIT_SHAKE_AREA_MARGIN        = 0x28,                                     /* 40 pixels */
    HIT_SHAKE_AREA_PITCH         = SCREEN_WIDTH + 2 * HIT_SHAKE_AREA_MARGIN, /* 0x190 = 400 bytes: row stride of the shake layout */
    HIT_SHAKE_AREA_SCREEN_OFFSET = HIT_SHAKE_AREA_MARGIN * HIT_SHAKE_AREA_PITCH
                                   + HIT_SHAKE_AREA_MARGIN                   /* 0x3EA8: screen (0,0) in the shake layout */
};

/* palette_op of fd2_rle_blit_sprite and fd2_blit_indexed_sprite.
 * RLE_PALETTE_OP_PASSTHROUGH copies the sprite's pixel bytes unchanged. Any
 * other value is an encoded operation: when its low 16 bits exceed 0xFF, each
 * pixel becomes ((src + bits 8-15) & 7) + bits 0-7 (tint); otherwise every
 * opaque pixel becomes the byte in bits 0-7 (silhouette). */
enum rle_palette_op {
    RLE_PALETTE_OP_PASSTHROUGH = -1
};
```

2. `fd2_blit_indexed_sprite` 呼叫的最後一個引數 `-1` 改成 `RLE_PALETTE_OP_PASSTHROUGH`（其他引數不動）。下表的行號是 `-1` 所在的行（以本紀錄寫成時的 src/ 為準）；每一行只有這一個 `-1` 是 `fd2_blit_indexed_sprite` 的最後一個引數，其他 `-1`（例如 `i * -10`）不動。函式標頭與其他註解裡的 `-1`（例如 `src/anim/anicine.c` 第 1314、1318 行的 `fd2_animate_spell_hit_cinematic` 標頭）不動：

| 檔案 | 行號 |
| --- | --- |
| src/anim/anicine.c | 267、549、550、657、662、679、681、858、882、940、950、955、966、1031、1039、1163、1166、1169、1173、1371、1374、1393、1396 |
| src/anim/aniend.c | 361、364、409、415、432、530、540、573、596、598、611、612、632、633、691、866 |
| src/anim/anispell.c | 154、232、324、343、409、649、651、670、706、776、791、792、806、816 |
| src/anim/anisummn.c | 37、90、99、108、288、386、500、635、800、808、817、822、1004、1127、1145、1313、1321、1362、1375 |
| src/field/chevt2.c | 684 |
| src/gfx/rndscene.c | 1287、1301、1319、1332 |
| src/spell/spellcin.c | 1244、1447、1457、1464、1471、1501 |

   共 83 處。行號若已移動，以「`fd2_blit_indexed_sprite(` 呼叫中最後一個引數是字面值 `-1`」定位：上列檔案中每一個這樣的呼叫都要換，數量必須是 83。

3. `src/anim/anicine.c` `fd2_execute_combat_hit_cinematic`：六個 `fd2_blit_indexed_sprite` 呼叫的第 4 個引數 `400` 改成 `HIT_SHAKE_AREA_PITCH`——第 940 行 `(int)dst, 400, -1);`、第 946 行 `400, sprite_palette_color);`、第 949 行 `(int)(workspace + 0x3EA8), 400,`、第 955 行 `(int)dst, 400, -1);`、第 962 行 `400, sprite_palette_color);`、第 965 行 `(int)(workspace + 0x3EA8), 400,`。同一段的 `0x3EA8`、`defender_y_offset * 400` 與 `fd2_blit_rectangle` 的 `400`、`0x190`（第 935、936、944、945、949、959、961、965、969 行）不在本單位改，由「交出的事項」中的單位處理。
4. `src/field/chevt2.c` `fd2_chapter_event_handler_3d__ch26_wode_recruit` 第 684 行：`fd2_blit_indexed_sprite(sprite_atlas, frame_idx, 0xABCE4, SCREEN_PITCH, -1);` 改成 `fd2_blit_indexed_sprite(sprite_atlas, frame_idx, PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97), SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH);`（與第 2 項的同一行合併為這一次修改）。同一個函式標頭第 643 行的 `0xABCE4` 不動。
5. `src/anim/anisummn.c` 第 805、814 行的 `0xF` 與第 1312、1320 行的 `4`（畫格索引）保留字面，不動。
6. 原型不動（`fd2_blit_indexed_sprite(uint32 sheet_ptr, uint32 sprite_idx, uint32 dst_buf, int32 dst_stride, uint32 palette_op)`）。tests/ 沒有引用這些字面值的 src/ 寫法，不需修改。
7. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/gfx` 建立 `hit_shake_area_geometry` 與 `rle_palette_op` 兩個 enum；沒有標籤、全域或函式簽章要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_indexed_sprite#4 | 0xffffffff | 83 | RLE_PALETTE_OP_PASSTHROUGH | 00029381-00029393, 0004e676-0004e67c, 0004e68c, 0004e67e-0004e688, 000297db, 00029b17, 000266b8, 000270cb | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| param:fd2_blit_indexed_sprite#3 | 0x190 | 6 | HIT_SHAKE_AREA_PITCH | 000297dd, 000297f7, 00029841, 00029ab1, 00029acb, 00029b19, 00029a62-00029a91, 00029854-0002987a, 00029803, 00029813 | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| param:fd2_blit_indexed_sprite#1 | 0xf | 2 | 0xF | 000266bf, 000266de, 000265fa, 00026667 | 保留字面：傳入的法術效果精靈表的畫格編號，同一個函式也把 0xF 寫進畫格狀態；畫格內容無法由程式碼說出 |
| param:fd2_blit_indexed_sprite#1 | 0x4 | 1 | 4 | 000270a5, 00027120 | 保留字面：傳入的法術效果精靈表的畫格編號，同一個函式也把 4 寫進畫格狀態；畫格內容無法由程式碼說出 |
| param:fd2_blit_indexed_sprite#2 | 0xabce4 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97) | 000357ae, 000357a7-000357b5 | VGA 畫面第 0x97 列第 0x24 欄：0xABCE4 − 0xA0000 = 0x97 × 0x140 + 0x24，列距參數是 0x140 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022ea9:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00022ecf:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00024387:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000243b5:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002445b:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026248:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000262a4:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000263ba:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026414:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002647d:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000264c7:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026693:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000266b8:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000266bf:0 | 0xF | 保留字面：傳入的法術效果精靈表的畫格編號，同一個函式也把 0xF 寫進畫格狀態；畫格內容無法由程式碼說出 |
| I:000266d5:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000266de:0 | 0xF | 保留字面：傳入的法術效果精靈表的畫格編號，同一個函式也把 0xF 寫進畫格狀態；畫格內容無法由程式碼說出 |
| I:000266e9:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026753:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000268c2:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026b06:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00026dcb:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002708a:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000270a5:0 | 4 | 保留字面：傳入的法術效果精靈表的畫格編號，同一個函式也把 4 寫進畫格狀態；畫格內容無法由程式碼說出 |
| I:000270cb:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027163:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027238:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027446:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027550:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027620:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002764d:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027671:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00027df3:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000281bd:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002822f:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00028286:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000282ea:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002839d:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002891e:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00028f73:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00028f89:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000291c1:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002923d:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029318:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029340:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002957b:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029651:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000297db:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000297dd:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:000297f7:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:0002983f:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029841:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:00029aaf:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029ab1:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:00029acb:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:00029b17:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029b19:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 的命中震動版面列距：畫面以列距 0x190 複製到合成區 +0x3EA8、在那裡畫精靈、再以列距 0x190 複製回 VGA |
| I:00029bbf:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029c3f:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029d6e:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:00029ef4:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002a408:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002a4f5:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002a652:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002ab58:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002abcb:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002ad26:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002add1:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b24e:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b2ae:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b2ce:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b3a5:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b47e:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b7ea:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b801:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b95f:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002b985:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002baa3:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002babb:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bbb0:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bbc8:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bd8b:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bdfa:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bee0:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bfc3:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002bfee:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c038:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c04b:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c0f4:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c11b:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c2d6:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:0002c72e:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000357a7:0 | RLE_PALETTE_OP_PASSTHROUGH | 第 5 個參數原樣轉成 fd2_rle_blit_sprite 的第 6 個參數，0x4E679 與 −1 相等時走原色複製路徑；83 筆都是 PUSH -0x1，部分推入後跳到共用的呼叫（0x29B17、0x266B8、0x270CB） |
| I:000357ae:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97) | VGA 畫面第 0x97 列第 0x24 欄：0xABCE4 − 0xA0000 = 0x97 × 0x140 + 0x24，列距參數是 0x140 |
