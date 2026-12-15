# param_fd2_blit_rectangle
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `fd2_blit_rectangle`（0x11EB0，`dst, dst_pitch, src, src_pitch, row_bytes, row_count`；`row_count` 是 `int32`，0x11EE3 `CMP EBX,dword ptr [ESP + 0x28]` 接 0x11EE7 `JL` 有號比較）的常數中、尚未被其他單位認領的兩種值。兩種值都沿用已定義的名稱，不新增常數。

1. **第 1 個參數 0xA0504（45 筆）：戰場視窗在 VGA 畫面上的左上角位址，寫成 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`。** 45 筆逐一讀過推入序列，全部是同一個呼叫形式：依序推入 `0xC0`（高 192 列）、`0x138`（寬 312）、`0x1C8`（來源列距，工作區）、來源（工作區、快照或備份緩衝區加 0x8088，或其中再加位移）、`0x140`（目的列距）、`0xA0504`，接著 `CALL 0x00011EB0`。例如 0x11D12-0x11D36、0x14068-0x1408C、0x1C425-0x1C43F（來源是 `[ESP+0x24]+0x8088` 的快照）、0x1CB47-0x1CB67（來源 `ESI+0x8088`）、0x24B93-0x24BC4（來源再加 `(EBX&1)*0x1C8` 的震動位移）、0x12F31-0x12F52（來源加步行捲動位移 EBP）。所以 0xA0504 = 0xA0000 + 4 × 0x140 + 4，是 312×192 戰場視窗在畫面上的第 4 列第 4 欄，與 `gfx.h` 既有的 `BATTLE_VIEW_SCREEN_OFFSET`（`4 * SCREEN_PITCH + 4` = 0x504，「視窗在 320 寬緩衝區中的左上角」）加上 `SCREEN_BASE`（0xA0000）完全相同。來源端的 0x8088 已寫成 `WORK_AREA_VIEW_OFFSET`，目的端寫成 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET` 後兩端對稱。不採用 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 4, 4)`：第 4 列第 4 欄本身就是「戰場視窗的位置」，已有名稱 `BATTLE_VIEW_SCREEN_OFFSET`，再拆成 4、4 會讓同一個幾何事實有兩種寫法。
   - src/ 有 46 個 `fd2_blit_rectangle(0xA0504, ...)` 呼叫而紀錄是 45 筆：`src/gfx/rndscene.c` `fd2_render_combat_combatant_panels` 第 765 行的呼叫在原版沒有自己的指令，是跳到 `fd2_composite_battle_frame` 的共用尾段 0x11D2C 推入目的地與目的列距（0x11D2C-0x11D36，I:00011d31:0 已註明），所以兩個 C 呼叫共用同一筆紀錄，寫法相同。
2. **第 2 個參數 0x190（1 筆，0x29A78）與第 4 個參數 0x190（1 筆，0x2985E）：命中震動版面的列距，寫成 `HIT_SHAKE_AREA_PITCH`。** 這個名稱由 param_fd2_blit_indexed_sprite 定義在 `src/include/gfx.h` 的 `enum hit_shake_area_geometry`（`SCREEN_WIDTH + 2 * HIT_SHAKE_AREA_MARGIN` = 0x190），本單位沿用。`fd2_execute_combat_hit_cinematic` 每個子畫格：0x29A62-0x29A91 推入 `0xC8`、`0x140`、`0x140`、`[ESP+0xC0]`（畫面來源，列距 0x140）、`0x190`、`[ESP+0xC4]+0x3EA8`，把 320×200 畫面複製到合成區的震動版面，0x190 是目的列距；0x29854-0x2987A 推入 `0xC8`、`0x140`、`0x190`、`[ESP+0xBC]+0x3EA8`、`0x140`、`0xA0000`，把同一個位置的 320×200 以來源列距 0x190 複製回畫面。兩筆都是同一個版面的列距，與 param_fd2_blit_indexed_sprite 的 6 筆（0x297DD 等）同義。

## 型別、長度、邊界與依據

- 兩個寫法都是既有 enum 常數的運算式，不新增宣告。`SCREEN_BASE`（`enum screen_memory`）與 `BATTLE_VIEW_SCREEN_OFFSET`（`enum battle_view_geometry`）都是 int 常數，和為 0xA0504，傳給 `uint32 dst` 時隱式轉換，編譯器摺成 `PUSH 0xa0504`（`68 04 05 0a 00`），指令不變。
- `HIT_SHAKE_AREA_PITCH` 摺成 0x190，`PUSH 0x190`（`68 90 01 00 00`）不變。
- 兩者都只當引數，沒有比較或算術，不涉及號性。
- 依據：0x11D12-0x11D36、0x14068-0x1408C、0x1C425-0x1C43F、0x24B93-0x24BC4、0x29A62-0x29A91、0x29854-0x2987A，其餘 41 筆的推入序列見「## 決定」與「## 紀錄對應」的 key（每筆都讀過 `PUSH 0xc0`…`CALL 0x00011eb0`）。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/base_work_area_geometry.md`「交出的事項」（0x14087）：0xA0504 寫成 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`。結論：成立，採用。讀過 0x14068-0x1408C 與其餘 44 筆，第 1 個參數都是 312×192 戰場視窗的目的地。
2. `rebuild_info/records/data/base_screen_buffer.md`「後續事項」第 2 項與「交出的事項」（0x14087）：合成畫面位址寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，拆不出 x、y 時寫成 `SCREEN_BASE + 具名位移`。結論：0xA0504 可拆成第 4 列第 4 欄，但這個位置已有名稱 `BATTLE_VIEW_SCREEN_OFFSET`（戰場視窗的位置），所以寫成 `SCREEN_BASE + 具名位移`，不另寫 `PIXEL_ADDR(..., 4, 4)`；依據 0x11D12-0x11D36（寬 0x138、高 0xC0 正是戰場視窗的尺寸）。
3. `rebuild_info/records/data/base_composite_area.md`「交出的事項」（0x2985E-0x2986A、0x29A78-0x29A84）：命中震動畫格以列距 0x190 使用合成區。結論：成立；本單位的 0x29A78、0x2985E 兩筆寫成 `HIT_SHAKE_AREA_PITCH`。0x3EA8（0x2986A、0x29A84）不是本單位的紀錄，param_fd2_blit_indexed_sprite 已交給 params_anim_anicine。
4. `rebuild_info/records/data/param_fd2_blit_indexed_sprite.md`「交出的事項」（I:00029a78:0、I:0002985e:0）：寫成 `HIT_SHAKE_AREA_PITCH`。結論：成立，採用；讀過 0x29A62-0x29A91 與 0x29854-0x2987A。

## 重大翻案

- `src/gfx/rndscene.c` 的註解說 0xA0504 是「HUD 列之後的第一個可見像素」與「模式 13h 的第一個可見像素」，這不對：畫面的第一個像素是 0xA0000，0xA0504 是 312×192 戰場視窗放在畫面第 4 列第 4 欄的左上角（四周留 4 像素的邊）。依據 0x11D12-0x11D36、0x1F499-0x1F4BD。

## 交出的事項

無

## 套用

src/ 修改（只換常數名與改註解，FD2.EXE 應逐 byte 不變）：

1. `src/include/gfx.h`：若檔中還沒有 `enum hit_shake_area_geometry`（param_fd2_blit_indexed_sprite 尚未套用），在 `enum composite_area_geometry { ... };` 之後、`/* Combat panel HP bar.` 那段註解之前加入下列區塊（與 `rebuild_info/records/data/param_fd2_blit_indexed_sprite.md`「## 套用」第 1 項的同名區塊逐字相同；已存在就不動）：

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
```

2. `fd2_blit_rectangle` 第 1 個引數的字面值 `0xa0504`／`0xA0504` 改成 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`（只改程式碼中的這個引數；改完一行超過該檔既有行寬時，在逗號後換行並照該檔既有的續行縮排）。逐檔逐行（行號是現在的行號）：
   - `src/anim/anicombt.c`：第 93、96、103、201、288、292、385、392、502、541、558、656 行。第 1015、1017 行的 `fd2_paint_char_sprite_at_world_with_mode(0xa0504, ...)` 不是本單位的紀錄，不改。
   - `src/anim/aniui.c`：第 114、715 行。
   - `src/anim/aniwalk.c`：第 103、172、254、324 行。
   - `src/battle/btl_aitg.c`：第 364、370 行（`0xa0504` 在續行的行首）。
   - `src/battle/btl_turn.c`：第 477、506、607 行。
   - `src/dialog/dialog.c`：第 868、989、1082 行。
   - `src/field/chtrans.c`：第 128 行。
   - `src/gfx/rndmenu.c`：第 209 行。
   - `src/gfx/rndscene.c`：第 110、765、959 行。
   - `src/input/input.c`：第 258、307 行。
   - `src/life/main.c`：第 502 行。
   - `src/spell/spellcin.c`：第 127、218、452、544、561、765、831、890、991 行。
   - `src/ui_menu/menucfg.c`：第 169、242 行。
   - `src/ui_menu/status.c`：第 488 行。
   上列 46 處以外，註解中描述原版 asm 的 `0xA0504`（例如 `rndscene.c` 第 83、713、716、917 行，`aniui.c` 第 87、620 行，`spellcin.c` 第 175、388、495、929 行，`rndmenu.c` 第 36 行，`status.c` 第 419 行，`tests/testglob.c` 第 1025 行）保留不動，只改下面第 4 項的兩處錯誤說明。
3. `src/anim/anicine.c` `fd2_execute_combat_hit_cinematic`：第 936 行 `fd2_blit_rectangle(dst, 400, framebuffer, SCREEN_PITCH, SCREEN_WIDTH, SCREEN_HEIGHT);` 的第 2 個引數 `400` 改成 `HIT_SHAKE_AREA_PITCH`；第 969 行 `fd2_blit_rectangle(SCREEN_BASE, SCREEN_PITCH, workspace + 0x3EA8, 0x190,` 的第 4 個引數 `0x190` 改成 `HIT_SHAKE_AREA_PITCH`。同一行的 `0x3EA8` 與第 940-965 行的 `400`、`0x3EA8` 屬於其他單位，不在本單位改。
4. `src/gfx/rndscene.c` 註解：
   - 第 74 行 ` * 0xA0504 (first visible pixel after the HUD strip; stride 320).` 改成 ` * 0xA0504 (SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET: column 4 of row 4; stride 320).`
   - 第 928 行 ` * 0xA0504 = first visible mode13h pixel, 0x140 = 320 (primary stride),` 改成 ` * 0xA0504 = SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET (battle view at column 4 of row 4), 0x140 = 320 (primary stride),`

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_blit_rectangle#0 | 0xa0504 | 45 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 00011d12-00011d36, 00014068-0001408c, 0001c425-0001c43f, 00024b93-00024bc4 | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| param:fd2_blit_rectangle#1 | 0x190 | 1 | HIT_SHAKE_AREA_PITCH | 00029a62-00029a91 | fd2_execute_combat_hit_cinematic 把畫面複製到合成區震動版面（+0x3EA8）的目的列距 |
| param:fd2_blit_rectangle#3 | 0x190 | 1 | HIT_SHAKE_AREA_PITCH | 00029854-0002987a | fd2_execute_combat_hit_cinematic 把震動版面（+0x3EA8）複製回畫面的來源列距 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000105a2:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00011d31:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00012f4d:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00013116:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001325f:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000133b7:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001379f:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00014087:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000140dd:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001756b:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000177b3:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00017970:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00018c53:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000198ee:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00019ae1:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00019d4f:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001a3c1:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001a4a3:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001a721:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001b370:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001c43a:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001c470:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001c4ab:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001c636:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001cb30:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001cb62:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001cd84:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001ced7:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001dc91:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001ddfb:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001de68:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001dfcd:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0001f4b8:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00021774:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00021981:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00021d36:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00021f73:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00022007:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00022521:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0002261d:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000226c8:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:000246ee:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00024bbf:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:0002985e:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 把震動版面（+0x3EA8）複製回畫面的來源列距 |
| I:00029a78:0 | HIT_SHAKE_AREA_PITCH | fd2_execute_combat_hit_cinematic 把畫面複製到合成區震動版面（+0x3EA8）的目的列距 |
| I:0002d081:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
| I:00032ae1:0 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET | 312×192 戰場視窗（寬 0x138、高 0xC0）在 VGA 畫面上的目的地：第 4 列第 4 欄；45 筆逐一讀過推入序列 |
