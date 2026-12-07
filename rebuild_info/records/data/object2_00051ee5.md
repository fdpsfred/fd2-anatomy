# object2_00051ee5
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x51EE5～0x52023，共 0x13F byte，全部是唯讀的初值表：每一張都是某個函式的區域陣列初值，編譯器把它放在資料區，函式開頭以 `MOVSD`／`REP MOVSD` 整段複製到堆疊後才以索引讀副本。沒有 struct、沒有新的 enum 或常數；設計內容是 10 個全域的切法、名稱、型別與註解。

| 位址 | 全域（套用後） | 型別 | 元素的意義 |
| --- | --- | --- | --- |
| 0x51EE5 | `data_fd2_dialog_advance_collapse_template` | `const int32[2]` | 對話確認提示兩個選項框的精靈組編號（0x10、0x11），`fd2_animate_dialog_page_advance_collapse` 收合動畫用 |
| 0x51EED | data_fd2_dialog_prompt_expand_template（新） | `const int32[2]` | 同樣兩個精靈組編號（0x10、0x11），`fd2_text_dialog_typewriter_loop` 展開動畫與選擇迴圈用 |
| 0x51EF5 | `data_fd2_ui_field_status_save_load_quit_menu_template` | `const int32[4]` | 狀態／存檔／讀檔／離開四個選項的精靈組編號（12～15） |
| 0x51F05 | `data_fd2_ui_item_command_menu_template` | `const int32[4]` | 道具指令四個選項的精靈組編號（8～11） |
| 0x51F15 | `data_fd2_animation_status_overlay_flicker_color_template` | `const uint8[30]` | 每個法術編號一個 byte；讀出後只傳給 callee 不讀的參數，對畫面沒有作用 |
| 0x51F33 | `data_fd2_animation_spell_sprite_offset_table` | `const uint8[33]` | 每個法術編號：命中動畫第 0 畫格在精靈表中的索引 |
| 0x51F54 | `data_fd2_animation_spell_frame_count_table` | `const uint8[33]` | 每個法術編號：命中動畫的畫格數 |
| 0x51F75 | `data_fd2_animation_spell_sfx_id_table` | `const uint8[33]` | 每個法術編號：第 0 畫格播放的法術音效庫樣本索引，0 表示不播 |
| 0x51F96 | `data_fd2_battle_job_magic_resist_table` | `const int32[28]` | 第（職業編號 −1）項：該職業承受的法術威力，以十分之一計 |
| 0x52006 | data_fd2_animation_spell_overlay_blink_color_base_table（改名） | `const uint8[30]` | 每個法術編號：命中閃爍所用 8 色色帶的起點色號 |

逐項裁決：

- **0x51EE5 拆成兩張 `int32[2]`。** 現在的 `int32[4]` 其實是兩個函式各自的 8 byte 初值：`fd2_animate_dialog_page_advance_collapse` 在 0x197F8 `MOV ESI,0x51ee5` 後以兩個 MOVSD（0x197FD、0x197FE）只複製前 8 byte；`fd2_text_dialog_typewriter_loop` 在 0x19966 `MOV ESI,0x51eed` 後以兩個 MOVSD（0x1996B、0x1996C）只複製後 8 byte。沒有任何指令把 16 byte 當成一個物件（對照同區的選單範本是一次 `MOV ECX,4`／`REP MOVSD` 複製 16 byte）。兩個函式的框架都是「2 個編號加 2 個位移」：位移由程式碼另外寫入（0x1980B／0x19813 寫 −16／+16，0x199B4／0x199BC 寫 0／0），不來自表。所以這是兩張各 2 項的表，依讀它的函式各取一名。原始碼的寫法（兩個函式各有一個 2 項的區域陣列初值）是由複製範圍得出的推論。
- **新表的名稱 data_fd2_dialog_prompt_expand_template。** `fd2_text_dialog_typewriter_loop` 先把兩個框從重疊位置左右展開（0x19AFB `SUB [ESP+8],4`、0x19B00 `ADD [ESP+0xC],4`，4 個畫格），再進入左右鍵選擇的迴圈（0x19DCB-0x19DE8 寫游標 0／1，0x19D16 讓被選中的框依振盪器換畫格）。名稱取「提示展開」，不取函式名中的 typewriter：第 254 則後續事項已指出該函式名與 asm 不符，交第 36 張處理，表名不跟著一個待改的函式名。第一張維持現名，它對應的函式名（advance_collapse）與 asm 相符（位移從 ∓16 收到 0）。
- **元素是精靈組編號，不是角落座標、也不是文字代號。** 兩個對話範本的元素在 0x198A5 `IMUL EDX,[ESP+ESI*4],0xC`（編號 ×3 項、每項 4 byte）與 0x19D0A-0x19D2C（編號 ×3 再加振盪器 ÷2）當 `data_fd2_menu_dialog_box_sprite_sheet_ptr`（0x53A89）開頭位移表的索引；兩個選單範本的元素在 `fd2_open_settings_dialog_with_slide` 的 0x174FB-0x17519 以「編號 ×3 + 狀態 ×2」當同一張位移表的索引。所以一組是位移表中連續 3 項。四張表的編號 8～11、12～15、0x10～0x11 是同一個編號空間。0x10、0x11 是「是／否」兩個框，是依呼叫者只在回傳 1 且游標為 0 時才執行動作（例如 0x17053-0x17063）所做的推論，沒有看過圖像。
- **元素型別維持 `int32`。** 四張範本只以 dword 讀取後做乘法與位址運算（0x198A5 的 IMUL、0x174FF 的 MOV 加移位），沒有能分辨號性的指令；維持現有宣告，與 `fd2_open_settings_dialog_with_slide` 的 `int32 *menu_options` 原型一致。
- **`data_fd2_animation_status_overlay_flicker_color_template` 不改名，註解改正。** 0x1C34B 以第 2 個參數（呼叫者傳入的是法術編號，見 `functions/fd2_animate_status_effect_overlay_flicker.md`）讀出 1 byte、0x1C34F 推入成為 `fd2_tile_blit_24x24_solid_color` 的第 4 個參數；該函式只讀前 3 個參數（0x4DDDD、0x4DDE0、0x4DDE3、0x4DDEB），填色是第 3 個參數的低 byte（0x4DDEB-0x4DDEE `MOV EAX,[EBP+0x10]`／`MOV AH,AL`），呼叫處傳的是列距 0x1C8，所以每個法術都以 0xC8 填色。表的值看起來是調色盤色號（大多 0xC0，法術 0x11～0x13 是 0x92／0x48／0xD8，法術 0x16 是 0x23），這只是推論：程式中沒有任何地方把它當顏色用。名稱描述的是它被傳入的位置（單色繪製函式的顏色參數），保留；註解寫明它沒有作用、索引是法術編號。
- **0x52006 改名：`mask` 與 asm 不符。** 0x1CDE9 讀出的 byte 在 0x1CDEE 推入成為 `fd2_tile_blit_24x24_with_tint_offset` 的第 4 個參數；該函式在 0x4DC46 把它放進 DL，每個不透明像素算成 `((像素 + 第 5 個參數) & 7) + DL`（0x4DC6B `ADD AL,AH`、0x4DC6D `AND AL,DH`（DH 是 0x4DC4E 設的 7）、0x4DC6F `ADD AL,DL`）。這個 byte 是加上去的色號基底，不是遮罩；真正的遮罩是 callee 內的常數 7。src/ 的原型已把這個參數叫 `color_base`，表名跟著改成 data_fd2_animation_spell_overlay_blink_color_base_table。
- **`data_fd2_battle_job_magic_resist_table` 的元素改成 `int32`。** 唯一的使用是 0x1C7AB `IMUL EDX,[ESP+ESI*4-4]`，被乘數是 0x1C7A8 以 MOVSX 有號讀出的法術威力，乘積在 0x1C7B5-0x1C7BA 以 `SAR EDX,0x1F`／`IDIV` 做有號除法。元素若是無號，C 的乘積與除法就會是無號的（DIV），與 IDIV 不符；所以元素是有號的。值是 4～10，改號性不影響任何結果。
- **元素數與複製長度以 `sizeof` 表示，不另設常數。** 四筆必要候選都是「REP MOVSD 的次數」，也就是編譯器由陣列大小算出的 dword 數，一律寫成由表的大小算出的式子：
  - 0x1CD2C 的 7（30 byte 的 dword 部分，餘 2 byte 由 0x1CD3A 的 MOVSW 補）：src/ 是 `memcpy` 的長度，改寫成 `sizeof(表)`，不留字面值 30。同函式群的另外四個 `memcpy` 長度（30、33、33、33）一併改成 `sizeof`，它們的 `MOV ECX` 在第 1 階段歸為 `compiler_idiom`，不在候選中。
  - 0x1C76E 的 0x1C（0x1C76E-0x1C77A 複製 0x70 byte）、0x19E07 與 0x1BBF1 的 4（0x19E07-0x19E15 與 0x1BBF1-0x1BBFF 各複製 16 byte）：表的元素是 dword，次數等於表的 byte 數除以 4，寫成 `sizeof(表) / sizeof(int32)`，與相鄰單位 object2_000514ca 對同一種樣式（複製選單範本後傳給同一個 `fd2_open_settings_dialog_with_slide`）的寫法一致。src/ 沒有整段複製（`fd2_calc_magic_damage` 直接索引全域表，兩個選單函式逐項指定），所以這是紀錄上的寫法，src/ 不必改寫。0x1C 與 `JOB_COUNT`（27）沒有 asm 上的關聯（索引是職業編號 −1，職業 0x01～0x1A 用到第 0～25 項，第 26、27 項沒有職業編號會讀到），不寫成 `JOB_COUNT + 1`。選單的 4 另外也是 callee 迴圈的固定次數（0x17534 `CMP ESI,0x4`），那些比較屬於 callee 所在的單位，本單位不為它定名。
- **Ghidra 的兩個 orphan 標籤刪除。** 0x51F25 在 30 byte 的閃爍範本內（+0x10）、0x52002 是職業魔法抗性表的第 27 項（+0x6C）；兩處都被整段複製涵蓋（0x1C2EF-0x1C2FD 複製 0x51F15 起 30 byte，0x1C76E-0x1C77A 複製 0x51F96 起 0x70 byte），不是獨立的資料，也不是「下一張表的項數」。刪除後兩個資料定義缺陷（標籤在已定義資料的中段）消失，不需要例外紀錄。
- **`fd2_calc_magic_damage` 對職業編號 0 的行為不在本單位。** 原版讀堆疊副本的第 −1 項（框架 −0x84），src/ 讀全域表前 4 byte；這是第 165 則後續事項（第 36、42 張），本單位只把 `src/table/btltab.c` 註解中未經驗證的「never looked up」改成事實敘述。

## 型別、長度、邊界與依據

- `data_fd2_dialog_advance_collapse_template`：0x51EE5，8 byte。0x197F6 `MOV EDI,ESP`、0x197F8 `MOV ESI,0x51ee5`、0x197FD 與 0x197FE 兩個 MOVSD 複製到框架的前兩個 dword；0x198A5 以 dword 讀副本。內容 `10 00 00 00 11 00 00 00`。
- data_fd2_dialog_prompt_expand_template：0x51EED，8 byte。0x19964 `MOV EDI,ESP`、0x19966 `MOV ESI,0x51eed`、0x1996B 與 0x1996C 兩個 MOVSD；0x19A98、0x19D0A 以 dword 讀副本。內容 `10 00 00 00 11 00 00 00`。下一個項目從 0x51EF5 開始，邊界相接。
- `data_fd2_ui_field_status_save_load_quit_menu_template`：0x51EF5，16 byte。0x19E07 `MOV ECX,0x4`、0x19E0C `LEA EDI,[ESP+0x10]`、0x19E10 `MOV ESI,0x51ef5`、0x19E15 REP MOVSD；副本的位址在 0x19EB1-0x19EB6 當第 1 個參數傳給 `fd2_open_settings_dialog_with_slide`，後者在 0x174FB-0x174FF 以 dword 讀第 ESI 項（ESI 為 0～3）。內容是 12、13、14、15。
- `data_fd2_ui_item_command_menu_template`：0x51F05，16 byte。0x1BBF1 `MOV ECX,0x4`、0x1BBF6 `LEA EDI,[ESP+0x34]`、0x1BBFA `MOV ESI,0x51f05`、0x1BBFF REP MOVSD；副本在 0x1BC72-0x1BC77 傳給同一個函式。內容是 8、9、10、11。
- `data_fd2_animation_status_overlay_flicker_color_template`：0x51F15，30 byte。0x1C2EF `MOV ECX,0x7`、0x1C2F6 `MOV ESI,0x51f15`、0x1C2FB REP MOVSD（28 byte）、0x1C2FD MOVSW（2 byte）；0x1C34B `MOVZX EAX,byte ptr [ESP+EBP]` 零擴充讀 1 byte，所以是 `uint8`。索引是第 2 個參數（0x1C2EB），沒有範圍檢查；呼叫者傳入的法術編號是 0x0D～0x1B，都在 30 項之內。
- `data_fd2_animation_spell_sprite_offset_table`、`data_fd2_animation_spell_frame_count_table`、`data_fd2_animation_spell_sfx_id_table`：0x51F33、0x51F54、0x51F75，各 33 byte。三段都是 `MOV ECX,0x8`／REP MOVSD（32 byte）加 MOVSB（1 byte）：0x1C4E4-0x1C4F4、0x1C4F5-0x1C503、0x1C504-0x1C514。讀取都是 MOVZX 或 byte 比較：0x1C67B（精靈索引，加畫格數後在 0x1C688 當 [0x53AD1] 精靈表的索引）、0x1C66F（畫格數，0x1C673 當迴圈上限）、0x1C647 `CMP byte ptr [ESP+EBP+0x24],0x0` 與 0x1C650（音效樣本索引，0x1C655 推入成為 `fd2_play_sfx_with_handle` 的第 2 個參數，音效庫是 [0x53B13]）。所以都是 `uint8`。索引是第 2 個參數法術編號（0x1C4DD），沒有範圍檢查；三張表只有 33 項（法術 0x00～0x20），法術編號 0x21～0x23 是否會傳進來不在本單位查核。音效樣本索引沒有 enum：`param_fd2_play_sfx_with_handle` 已決定法術音效庫的索引保留數字。
- `data_fd2_battle_job_magic_resist_table`：0x51F96，0x70 byte（28 個 dword）。0x1C76E `MOV ECX,0x1c`、0x1C773 `MOV EDI,ESP`、0x1C775 `MOV ESI,0x51f96`、0x1C77A REP MOVSD；0x1C7AB 以 `[ESP+ESI*4-4]` 讀副本，ESI 是 0x1C792 零擴充讀出的 `runtime_char.job_id`。號性依據見「設計」。內容與 src/ 的初值逐 byte 相同（第 26 項 10、第 27 項 7）。
- data_fd2_animation_spell_overlay_blink_color_base_table：0x52006，30 byte。0x1CD2C `MOV ECX,0x7`、0x1CD33 `MOV ESI,0x52006`、0x1CD38 REP MOVSD、0x1CD3A MOVSW；0x1CDE9 `MOVZX EAX,byte ptr [ESP+EBP+0x4]` 零擴充讀 1 byte，所以是 `uint8`。表在 0x52024 結束，接著是 `data_fd2_battle_spell_bit_mask_lookup_table`（別的單位）。
- 唯讀：範圍內的存取只有上述各段的取位址（有 fixup 的 `MOV ESI,imm32`）與 MOVSD／MOVSW／MOVSB 讀取，沒有寫入（`tools/data_evidence/` 的 `access.tsv` 中 0x51EE5～0x52023 沒有 W），全部宣告成 `const`。
- 內容：以 `read_memory` 讀 0x51EE5 起 0x13F byte，與 src/ 現有的初值逐 byte 相同；拆開與改名不改變任何 byte。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00051ee5 | data_fd2_dialog_advance_collapse_template | const int32[2] | 000197f6-000197fe, 000198a5 |
| 00051eed | data_fd2_dialog_prompt_expand_template | const int32[2] | 00019964-0001996c, 00019a98, 00019d0a |
| 00051ef5 | data_fd2_ui_field_status_save_load_quit_menu_template | const int32[4] | 00019e07-00019e15, 000174fb-000174ff |
| 00051f05 | data_fd2_ui_item_command_menu_template | const int32[4] | 0001bbf1-0001bbff, 000174fb-000174ff |
| 00051f15 | data_fd2_animation_status_overlay_flicker_color_template | const uint8[30] | 0001c2ef-0001c2fd, 0001c34b |
| 00051f33 | data_fd2_animation_spell_sprite_offset_table | const uint8[33] | 0001c4e4-0001c4f4, 0001c67b |
| 00051f54 | data_fd2_animation_spell_frame_count_table | const uint8[33] | 0001c4f5-0001c503, 0001c66f |
| 00051f75 | data_fd2_animation_spell_sfx_id_table | const uint8[33] | 0001c504-0001c514, 0001c647, 0001c650 |
| 00051f96 | data_fd2_battle_job_magic_resist_table | const int32[28] | 0001c76e-0001c77a, 0001c7a8-0001c7ba |
| 00052006 | data_fd2_animation_spell_overlay_blink_color_base_table | const uint8[30] | 0001cd2c-0001cd3a, 0001cde9 |

## 後續事項

- 160：屬實。0x1C34B 讀出的 byte 在 0x1C34F 推入成為 `fd2_tile_blit_24x24_solid_color` 的第 4 個參數；該函式只讀 [EBP+8]、[EBP+0xC]、[EBP+0x10]（0x4DDDD、0x4DDE0、0x4DDE3、0x4DDEB），填色是 0x4DDEB-0x4DDEE 取的第 3 個參數低 byte，呼叫處 0x1C350 推入 0x1C8，所以一律是 0xC8。索引是法術編號，不是狀態種類。本單位改正表的註解（`src/table/anitab.c` 與 `src/include/anim.h`，見「套用」）；`src/anim/anicombt.c` 函式標頭中「status_kind selects the silhouette colour」那一句是函式標頭（與 Ghidra plate 同文），連同參數改名交第 36 張（第 590、591 則後續事項已指向同一處）。
- 256：屬實。`fd2_animate_dialog_page_advance_collapse` 在 0x1980B、0x19813 把兩個位移設成 −16、+16，每畫格 0x19903 `ADD [ESP+8],4`、0x19908 `SUB [ESP+0xC],4` 收到 0；`fd2_text_dialog_typewriter_loop` 在 0x199B4、0x199BC 設成 0、0，每畫格 0x19AFB `SUB [ESP+8],4`、0x19B00 `ADD [ESP+0xC],4` 展開到 −16、+16。本單位把表拆成兩張並重寫 `src/table/dlgtab.c` 的註解，兩種初值各寫在自己的表下。

已 commit 的其他設計紀錄的「交出的事項」中，沒有指名本單位、本單位候選的 key 或 0x51EE5～0x52023 位址的項目。

## 重大翻案

- 「狀態效果閃爍的顏色表」（0x51F15）其實對畫面完全沒有作用：程式依法術編號（不是狀態種類）讀出一個 byte，卻把它傳給一個繪製函式從來不讀的參數，實際畫出來的顏色永遠是 0xC8；src/ 註解說它決定剪影顏色是錯的（0x1C34B、0x1C34F、0x4DDEB-0x4DDEE）。
- 「法術命中閃爍的遮罩表」（0x52006）不是遮罩，而是每個法術所用 8 色色帶的起點色號：繪製函式把它直接加到像素值上，真正的遮罩是函式裡固定的 7；表因此改名為 data_fd2_animation_spell_overlay_blink_color_base_table（0x1CDE9、0x1CDEE、0x4DC46、0x4DC6B-0x4DC6F）。
- 對話框的「收合範本」（0x51EE5，原本當成一張 4 項的表）其實是兩張各 2 項的表，分別屬於收合動畫與展開動畫兩個函式；內容也不是「角落」精靈或座標，而是確認提示兩個選項框的精靈組編號。src/ 註解說位移初值是 ±16，只對收合成立，展開是從 0 開始（0x197F8-0x197FE、0x19966-0x1996C、0x1980B、0x19813、0x199B4、0x199BC）。
- 職業魔法抗性表（0x51F96）的元素是有號整數：它只和有號的法術威力相乘、再做有號除法，宣告由 uint32 改成 int32（0x1C7A8-0x1C7BA）。

## 交出的事項

- 給第 36 張（逐函式改寫），位置 `src/dialog/dialog.c` 的 `fd2_text_dialog_typewriter_loop` 與 `fd2_animate_dialog_page_advance_collapse`：函式標頭註解仍寫「corner sprites」「template[0]／template[1]」「[0..1] = template[2..3]」，拆表後應改成兩張表各自的名稱與「選項框的精靈組編號」；區域陣列 `corner_state[4]` 其實是 2 個編號加 2 個位移（0x197FD-0x19813、0x1996B-0x199BC）。本單位為了不動 plate，沒有改函式標頭。
- 給第 36 張，位置 `src/anim/anicombt.c` 的 `fd2_animate_spell_overlay_blink`：函式標頭註解稱 0x52006 的表為「tint-mask byte table」，應改成色帶起點色號表（0x1CDE9-0x1CDEE、0x4DC6B-0x4DC6F）；`fd2_animate_status_effect_overlay_flicker` 標頭的「status_kind selects the silhouette colour」見後續事項 160。
- 給編排者（知識庫與工具）：
  - `program_info/anim.md` 兩處寫著舊名 `data_fd2_animation_spell_overlay_blink_mask_table`（0x52006），要改成新名並改掉「mask」的說法；0x51F15 的表若有「決定顏色」的敘述也要改（依據同「重大翻案」）。
  - `rebuild_info/records/functions/fd2_text_dialog_typewriter_loop.md`「只以位址傳出的堆疊實體」寫「`data_fd2_dialog_advance_collapse_template` 的第 2、3 項」，拆表後是 data_fd2_dialog_prompt_expand_template 的第 0、1 項（0x19966-0x1996C）。
  - `tools/data_emit/data/data_routing.json` 以舊名 `data_fd2_animation_spell_overlay_blink_mask_table` 當 key，且沒有 0x51EED 的新表；`tools/src_refine/data/src_info.json`、`src_info_by_name.json` 是已完工 pipeline 的歷史紀錄，本單位不改。
- 給第 42 張（未用與痕跡調查）：`data_fd2_animation_status_overlay_flicker_color_template` 整張表對畫面沒有作用（0x1C34B、0x1C34F、0x4DDDD-0x4DDEE）。`data_fd2_battle_job_magic_resist_table` 的 28 項都會被讀到，不是痕跡：索引是職業編號 −1（0x1C792、0x1C7AB），第 26 項屬職業 0x1B（敵方資料 0x41～0x43），第 27 項屬職業 0x1C（敵方資料 0x35、角色基本資料 0x1C）。

## 套用

src/ 的修改只有：一張表拆成兩張（內容與順序不變）、一個全域改名、一張表的元素號性、`memcpy` 長度改成 `sizeof`、註解。不改任何運算，FD2.EXE 預期只有名稱的差異，以 `apply.py gate` 判定 identical 或 eqcheck PASS。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。任何一處改寫後 codegen 不同，套用者把該處恢復原狀並回報受阻。

1. `src/table/dlgtab.c`：把從 `/* ----` 開頭、內文第一行是 ` * data_fd2_dialog_advance_collapse_template @ 0x51EE5  (16 bytes, int32[4])` 的整段註解，連同其後的定義 `const int32 data_fd2_dialog_advance_collapse_template[4] = { 0x10, 0x11, 0x10, 0x11 };`，換成：
   ```
   /* ----------------------------------------------------------------
    * data_fd2_dialog_advance_collapse_template @ 0x51EE5  (8 bytes, int32[2])
    * data_fd2_dialog_prompt_expand_template    @ 0x51EED  (8 bytes, int32[2])
    *
    * Sprite group numbers {0x10, 0x11} of the two option boxes of the dialog
    * confirmation prompt. A group is three consecutive entries of the offset
    * table at the start of data_fd2_menu_dialog_box_sprite_sheet_ptr: a reader
    * fetches entry group * 3 plus a frame number.
    *
    * Each table is the initial value of a local array of its one reader, which
    * copies it with two MOVSD:
    *   data_fd2_dialog_advance_collapse_template
    *       fd2_animate_dialog_page_advance_collapse (MOV ESI,0x51EE5 @ 0x197F8).
    *       The two box offsets start at -16 / +16 and step by 4 per frame to 0.
    *   data_fd2_dialog_prompt_expand_template
    *       fd2_text_dialog_typewriter_loop (MOV ESI,0x51EED @ 0x19966).
    *       The two box offsets start at 0 and step by 4 per frame to -16 / +16.
    * The offsets are locals set in code, not part of these tables.
    * Read-only; no writers.
    */
   const int32 data_fd2_dialog_advance_collapse_template[2] = { 0x10, 0x11 };
   const int32 data_fd2_dialog_prompt_expand_template[2] = { 0x10, 0x11 };
   ```
   兩個定義必須相鄰、依這個順序，中間不能插入其他定義。
2. `src/include/dialog.h`：`extern const int32 data_fd2_dialog_advance_collapse_template[4];        /* 0x51EE5 */` 那一行換成兩行：
   ```
   extern const int32 data_fd2_dialog_advance_collapse_template[2];        /* 0x51EE5  {0x10,0x11}: sprite group numbers of the two prompt option boxes, for fd2_animate_dialog_page_advance_collapse */
   extern const int32 data_fd2_dialog_prompt_expand_template[2];           /* 0x51EED  {0x10,0x11}: the same two sprite group numbers, for fd2_text_dialog_typewriter_loop */
   ```
3. `src/dialog/dialog.c` 的 `fd2_text_dialog_typewriter_loop`：
   - `corner_state[0] = data_fd2_dialog_advance_collapse_template[2];` 改成 `corner_state[0] = data_fd2_dialog_prompt_expand_template[0];`
   - `corner_state[1] = data_fd2_dialog_advance_collapse_template[3];` 改成 `corner_state[1] = data_fd2_dialog_prompt_expand_template[1];`
   `fd2_animate_dialog_page_advance_collapse` 中讀 `[0]`、`[1]` 的兩行不改。
4. `src/include/anim.h`：下列五行換成（只改註解，第五行同時改名）：
   ```
   extern const uint8 data_fd2_animation_status_overlay_flicker_color_template[30]; /* 0x51F15  per spell id; only passed to an argument its callee never reads */
   ```
   ```
   extern const uint8 data_fd2_animation_spell_sprite_offset_table[33];    /* 0x51F33  per spell id: sprite index of frame 0 of the impact animation */
   extern const uint8 data_fd2_animation_spell_frame_count_table[33];      /* 0x51F54  per spell id: frame count of the impact animation */
   extern const uint8 data_fd2_animation_spell_sfx_id_table[33];        /* 0x51F75  per spell id: sample index in the spell sfx bank played on frame 0, 0 = none */
   extern const uint8 data_fd2_animation_spell_overlay_blink_color_base_table[30]; /* 0x52006  per spell id: first palette index of the 8-colour blink ramp */
   ```
   （第一行原本是 `... _flicker_color_template[30]; /* 0x51F15 */`；後四行原本依序是 `/* 0x51F33 */`、`/* 0x51F54 */`、`/* 0x51F75 */` 與 `data_fd2_animation_spell_overlay_blink_mask_table[30]; /* 0x52006 */`。其間三張閃光色表（`data_fd2_animation_spell_palette_flash_r_table` 等）的宣告不動。）
5. `src/anim/anicombt.c`：
   - `memcpy(tmp_copy, data_fd2_animation_status_overlay_flicker_color_template, 30);` 改成 `memcpy(tmp_copy, data_fd2_animation_status_overlay_flicker_color_template, sizeof(data_fd2_animation_status_overlay_flicker_color_template));`
   - `memcpy(sprite_off_tbl, data_fd2_animation_spell_sprite_offset_table, 33);` 改成 `memcpy(sprite_off_tbl, data_fd2_animation_spell_sprite_offset_table, sizeof(data_fd2_animation_spell_sprite_offset_table));`
   - `memcpy(frame_count_tbl, data_fd2_animation_spell_frame_count_table, 33);` 改成 `memcpy(frame_count_tbl, data_fd2_animation_spell_frame_count_table, sizeof(data_fd2_animation_spell_frame_count_table));`
   - `memcpy(sfx_frame_tbl, data_fd2_animation_spell_sfx_id_table, 33);` 改成 `memcpy(sfx_frame_tbl, data_fd2_animation_spell_sfx_id_table, sizeof(data_fd2_animation_spell_sfx_id_table));`
   - `memcpy(mask_tbl, data_fd2_animation_spell_overlay_blink_mask_table, 30);` 改成 `memcpy(mask_tbl, data_fd2_animation_spell_overlay_blink_color_base_table, sizeof(data_fd2_animation_spell_overlay_blink_color_base_table));`
   - `fd2_animate_spell_overlay_blink` 本體內、緊接在上一項 `memcpy` 之前的註解 `/* snapshot the per-spell tint-mask byte table (7 dwords + 1 word = 30B) */` 改成 `/* snapshot the per-spell colour-base byte table (7 dwords + 1 word = 30B) */`。
   區域變數名（`tmp_copy`、`mask_tbl` 等）與函式標頭不改。
6. `src/table/anitab.c`：
   - 內文第一行是 ` * data_fd2_animation_status_overlay_flicker_color_template @ 0x51F15  (30 bytes, uint8[30])` 的整段註解換成：
     ```
     /* ----------------------------------------------------------------
      * data_fd2_animation_status_overlay_flicker_color_template @ 0x51F15  (30 bytes, uint8[30])
      *
      * One byte per spell id 0x00..0x1D for the "status effect applied" flicker
      * animation. Sole reader fd2_animate_status_effect_overlay_flicker
      * (@ 0x1C2DA) copies the table into a stack array (MOV ECX,7 / REP MOVSD /
      * MOVSW @ 0x1C2EF..0x1C2FD = 30 bytes), reads the byte of its 2nd parameter,
      * the spell id (MOVZX @ 0x1C34B), and passes it as the 4th argument of
      * fd2_tile_blit_24x24_solid_color (PUSH @ 0x1C34F).
      *
      * The value has no effect: fd2_tile_blit_24x24_solid_color reads only its
      * first three arguments and fills with the low byte of the 3rd one, the row
      * pitch 0x1C8, so every spell is drawn in colour 0xC8. The values look like
      * palette indices (0xC0 for most spells; 0x92 / 0x48 / 0xD8 for spells
      * 0x11..0x13, 0x23 for spell 0x16), but nothing in the program uses them
      * as such.
      *
      * Read-only; the next table begins at +30 (0x51F33).
      */
     ```
   - `data_fd2_animation_spell_sfx_id_table` 註解中的 ` * next distinct table (data_fd2_animation_spell_overlay_blink_mask_table)` 改成 ` * next distinct table (data_fd2_animation_spell_overlay_blink_color_base_table)`。
   - 內文第一行是 ` * data_fd2_animation_spell_overlay_blink_mask_table @ 0x52006  (30 bytes)` 的整段註解換成下列文字，其後的定義只改名稱（`const uint8 data_fd2_animation_spell_overlay_blink_color_base_table[30] = {`，初值不變）：
     ```
     /* ----------------------------------------------------------------
      * data_fd2_animation_spell_overlay_blink_color_base_table @ 0x52006  (30 bytes, uint8[30])
      *
      * First palette index of the 8-colour ramp each spell's hit overlay blinks
      * in, one byte per spell id 0x00..0x1D. Sole reader
      * fd2_animate_spell_overlay_blink (@ 0x1CD17) copies the table into a stack
      * array (MOV ECX,7 / REP MOVSD / MOVSW @ 0x1CD2C..0x1CD3A = 30 bytes) and
      * passes the byte of its spell id (MOVZX @ 0x1CDE9) as the 4th argument
      * (color_base) of fd2_tile_blit_24x24_with_tint_offset, which draws every
      * opaque pixel as color_base + ((pixel + tint_offset) & 7)
      * (ADD AL,AH / AND AL,DH / ADD AL,DL @ 0x4DC6B..0x4DC6F, DH = 7).
      *
      * Read-only; the table ends where
      * data_fd2_battle_spell_bit_mask_lookup_table begins (0x52024).
      */
     ```
7. `src/include/ui_menu.h`：只改兩行的行尾註解：
   - `data_fd2_ui_field_status_save_load_quit_menu_template[4];` 那一行的 `/* 0x51EF5 */` 改成 `/* 0x51EF5  {12,13,14,15}: option sprite group numbers */`
   - `data_fd2_ui_item_command_menu_template[4];` 那一行的 `/* 0x51F05  const {8,9,10,11} */` 改成 `/* 0x51F05  {8,9,10,11}: option sprite group numbers */`
8. `src/include/battle.h`：`extern const uint32 data_fd2_battle_job_magic_resist_table[28];               /* 0x51F96 */` 改成 `extern const int32  data_fd2_battle_job_magic_resist_table[28];               /* 0x51F96  [job_id - 1]: spell power taken, in tenths */`
9. `src/table/btltab.c`：
   - 定義 `const uint32 data_fd2_battle_job_magic_resist_table[28] = {` 改成 `const int32 data_fd2_battle_job_magic_resist_table[28] = {`（初值不變）。
   - 其上註解的第一行 ` * data_fd2_battle_job_magic_resist_table @ 0x51F96  (112 bytes, uint32[28])` 改成 ` * data_fd2_battle_job_magic_resist_table @ 0x51F96  (112 bytes, int32[28])`。
   - 同一段註解的 ` *         -> stride 4, element = uint32, index = bJob_id - 1` 改成 ` *         -> stride 4, element = int32 (signed IMUL / IDIV), index = job_id - 1`。
   - 同一段註解的兩行 ` * 26 defined non-dragon jobs (job_id 0x01..0x1A -> index 0..25); job 0x00 (the` 與 ` * dragon) has no entry and is never looked up. Indices 26..27 are trailing` 改成 ` * 26 defined non-dragon jobs (job_id 0x01..0x1A -> index 0..25); job 0x00` 與 ` * (JOB_DRAGON) has no entry: its index is -1. Indices 26..27 are trailing`。
10. `src/battle/battle.c` 的 `fd2_calc_magic_damage`：區域變數宣告 `uint32 resist;` 改成 `int32 resist;`。其餘（`resist = data_fd2_battle_job_magic_resist_table[(uint32)job_id - 1];`、`(int)resist`）不改。
11. tests/ 不需修改：tests/ 的原始碼沒有引用被拆開或改名的兩個識別字。`tools/emu/test_emu.py` 只以名稱引用 `data_fd2_battle_job_magic_resist_table`，名稱不變。

Ghidra：`ghidra_apply.py` 依「## 全域型別」表把 0x51EE5 的 `int[4]` 改成 2 項、在 0x51EED 建立 2 項的資料與標籤 data_fd2_dialog_prompt_expand_template、把 0x51F96 改成有號、在 0x52006 建立新名稱的標籤；依「## Ghidra 標籤」表刪除兩個 orphan 標籤與 0x52006 的舊名標籤、刪除 10 筆誤推的引用。兩個「標籤在已定義資料中段」的資料定義缺陷隨 orphan 標籤刪除而消失。

誤推引用的說明：0x1C2FD、0x1C4F4、0x1C503、0x1C514、0x1CD3A 五條 MOVSW／MOVSB 接在 REP MOVSD 之後，實際讀的是表尾（0x51F31、0x51F53、0x51F74、0x51F95、0x52022），Ghidra 卻把 REP 當成只前進一個 dword、推出「表起點 +4」；0x1199C、0x1712D、0x1D890、0x1D95C、0x1D9EC 五條 `CALL dword ptr [EAX*4+0x51b91]` 被套上索引 0xFF 而指到 0x51B91 + 0xFF×4 = 0x51F8D，但這五處都在 `CMP dword ptr [0x51a8f],0xff`／`JZ` 跳過之後才執行，索引不可能是 0xFF，而且 0x51F8D 在 `data_fd2_animation_spell_sfx_id_table` 裡，與那張函式指標表無關。

### 手動

- 0x51EE5 的 PLATE 註解整段換成：`data_fd2_dialog_advance_collapse_template (int32[2] @ 0x51EE5): sprite group numbers {0x10, 0x11} of the two option boxes of the dialog confirmation prompt (a group is three consecutive entries of the offset table at the start of data_fd2_menu_dialog_box_sprite_sheet_ptr). Initial value of a local array of fd2_animate_dialog_page_advance_collapse, copied with two MOVSD at 0x197FD. Read-only.`
- 在 0x51EED 設 PLATE 註解：`data_fd2_dialog_prompt_expand_template (int32[2] @ 0x51EED): the same two sprite group numbers {0x10, 0x11}. Initial value of a local array of fd2_text_dialog_typewriter_loop, copied with two MOVSD at 0x1996B. Read-only.`
- 刪除 0x51EF5 的 PRE 註解（以 `data_fd2_ui_save_load_newgame_menu_template (16B int[4]` 開頭，舊名稱與錯誤的 text-token 說法）。
- 0x51EF5 的 PLATE 註解整段換成：`data_fd2_ui_field_status_save_load_quit_menu_template (int32[4] @ 0x51EF5): option sprite group numbers {12, 13, 14, 15} (Status / Save / Load / Quit). fd2_field_menu_status_save_load_quit_dispatch copies the four dwords to a local array (REP MOVSD at 0x19E15) and passes it to fd2_open_settings_dialog_with_slide, which fetches sprite entry group * 3 + state * 2 of data_fd2_menu_dialog_box_sprite_sheet_ptr. Read-only.`
- 0x51F05 的 PLATE 註解整段換成：`data_fd2_ui_item_command_menu_template (int32[4] @ 0x51F05): option sprite group numbers {8, 9, 10, 11} (Use / Give / Sort-Equip / Drop). fd2_item_command_menu_dispatch copies the four dwords to a local array (REP MOVSD at 0x1BBFF) and passes it to fd2_open_settings_dialog_with_slide, which fetches sprite entry group * 3 + state * 2 of data_fd2_menu_dialog_box_sprite_sheet_ptr. Read-only.`
- 刪除 0x51F15 的 PRE 註解（以 `data_fd2_animation_status_overlay_flicker_color_template (16B int[4]` 開頭）。
- 0x51F15 的 PLATE 註解整段換成：`data_fd2_animation_status_overlay_flicker_color_template (uint8[30] @ 0x51F15): one byte per spell id 0x00..0x1D. fd2_animate_status_effect_overlay_flicker copies the table to the stack (0x1C2EF..0x1C2FD), reads the byte of its spell id (0x1C34B) and passes it as the 4th argument of fd2_tile_blit_24x24_solid_color, which never reads that argument: the value has no effect, every spell is drawn in colour 0xC8 (the low byte of the pitch argument). Read-only.`
- 刪除 0x51F25 的 PRE 註解（以 `final_unreachable_unknown — 14 bytes immediately following` 開頭；這 14 byte 是 0x51F15 那張表的 +0x10～+0x1D）。
- 刪除 0x51F33 的 PRE 註解（以 `data_fd2_animation_spell_sprite_offset_table (33B byte[33]` 開頭；與 PLATE 重複，且含未經核對的法術分類與舊名稱）。
- 刪除 0x51F54 的 PRE 註解（以 `data_fd2_animation_spell_frame_count_table (33B byte[33]` 開頭；與 PLATE 重複，且含舊名稱）。
- 0x51F54 的 PLATE 註解整段換成（原文仍含舊名稱 `spell_sprite_offset_table`、`spell_frame_count_table`、`spell_sfx_frame_table`）：`data_fd2_animation_spell_frame_count_table (uint8[33] @ 0x51F54): per spell id, the frame count of the per-target spell impact animation. Second of three parallel 33-byte tables read by fd2_animate_spell_impact_per_target: data_fd2_animation_spell_sprite_offset_table @ 0x51F33 (sprite index of frame 0), this table, and data_fd2_animation_spell_sfx_id_table @ 0x51F75 (sample index played on frame 0, 0 = none). The reader copies it to the stack (MOV ECX,8 / REP MOVSD / MOVSB at 0x1C4F5..0x1C503 = 33 bytes) and uses the byte of its spell id (MOVZX at 0x1C66F) as the frame loop bound (CMP at 0x1C673). Read-only.`
- 刪除 0x51F96 的 EOL 註解（以 `job_magic_resist_table: dword[27]` 開頭；項數錯誤）。
- 0x51F96 的 PLATE 註解整段換成：`data_fd2_battle_job_magic_resist_table (int32[28] @ 0x51F96): spell power a defender of each job takes, in tenths, indexed by job_id - 1. fd2_calc_magic_damage copies the 28 dwords to the stack (MOV ECX,0x1C / REP MOVSD at 0x1C76E..0x1C77A) and computes (spell power * entry) / 10 with signed IMUL / IDIV (0x1C7AB..0x1C7BA). job_id 0x01..0x1A use entries 0..25; entries 26 and 27 are reached by no job id. Read-only.`
- 刪除 0x52002 的 PRE 註解（以 `final_unreachable_unknown — 4-byte dword = 7 immediately preceding` 開頭；這個 dword 是職業魔法抗性表的第 27 項）。
- 刪除 0x52006 的 PRE 註解（以 `data_fd2_animation_spell_overlay_blink_mask_table (28B byte[28]` 開頭）。
- 0x52006 的 PLATE 註解整段換成：`data_fd2_animation_spell_overlay_blink_color_base_table (uint8[30] @ 0x52006): first palette index of the 8-colour ramp each spell's hit overlay blinks in, one byte per spell id 0x00..0x1D. fd2_animate_spell_overlay_blink copies the table to the stack (0x1CD2C..0x1CD3A) and passes the byte of its spell id (0x1CDE9) as the color_base argument of fd2_tile_blit_24x24_with_tint_offset, which draws color_base + ((pixel + tint_offset) & 7). Read-only.`

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00051ee5 | data_fd2_dialog_advance_collapse_template | 同名 | data_fd2_dialog_advance_collapse_template | 000197f8, 000197fd, 000197fe |
| 00051ef5 | data_fd2_ui_field_status_save_load_quit_menu_template | 同名 | data_fd2_ui_field_status_save_load_quit_menu_template | 00019e07-00019e15 |
| 00051f05 | data_fd2_ui_item_command_menu_template | 同名 | data_fd2_ui_item_command_menu_template | 0001bbf1-0001bbff |
| 00051f15 | data_fd2_animation_status_overlay_flicker_color_template | 同名 | data_fd2_animation_status_overlay_flicker_color_template | 0001c2ef-0001c2fd |
| 00051f25 | data_orphan_51f25_14b_mostly_c0_after_flicker_final_unreachable_unknown | 刪除 | | 0001c2ef-0001c2fd |
| 00051f33 | data_fd2_animation_spell_sprite_offset_table | 同名 | data_fd2_animation_spell_sprite_offset_table | 0001c4e4-0001c4f4 |
| 00051f54 | data_fd2_animation_spell_frame_count_table | 同名 | data_fd2_animation_spell_frame_count_table | 0001c4f5-0001c503 |
| 00051f75 | data_fd2_animation_spell_sfx_id_table | 同名 | data_fd2_animation_spell_sfx_id_table | 0001c504-0001c514 |
| 00051f96 | data_fd2_battle_job_magic_resist_table | 同名 | data_fd2_battle_job_magic_resist_table | 0001c76e-0001c77a |
| 00052002 | data_orphan_52002_dword7_dead_count_prefix_final_unreachable_unknown | 刪除 | | 0001c76e-0001c77a |
| 00052006 | data_fd2_animation_spell_overlay_blink_mask_table | 刪除 | 舊名；同一位址的新名稱 data_fd2_animation_spell_overlay_blink_color_base_table 由「全域型別」表建立 | 0001cde9, 0001cdee, 0004dc46, 0004dc6b-0004dc6f |
| 00051ee5 | ref:000197fd | 保留引用 | | 000197f8, 000197fd |
| 00051ee9 | ref:000197fe | 保留引用 | | 000197fd, 000197fe |
| 00051eed | ref:0001996b | 保留引用 | | 00019966, 0001996b |
| 00051ef1 | ref:0001996c | 保留引用 | | 0001996b, 0001996c |
| 00051ef5 | ref:00019e15 | 保留引用 | | 00019e07-00019e15 |
| 00051ef9 | ref:00019e15 | 保留引用 | | 00019e07-00019e15 |
| 00051f05 | ref:0001bbff | 保留引用 | | 0001bbf1-0001bbff |
| 00051f09 | ref:0001bbff | 保留引用 | | 0001bbf1-0001bbff |
| 00051f15 | ref:0001c2fb | 保留引用 | | 0001c2ef-0001c2fb |
| 00051f19 | ref:0001c2fb | 保留引用 | | 0001c2ef-0001c2fb |
| 00051f19 | ref:0001c2fd | 刪除引用 | | 0001c2ef-0001c2fd |
| 00051f33 | ref:0001c4f2 | 保留引用 | | 0001c4e4-0001c4f2 |
| 00051f37 | ref:0001c4f2 | 保留引用 | | 0001c4e4-0001c4f2 |
| 00051f37 | ref:0001c4f4 | 刪除引用 | | 0001c4e4-0001c4f4 |
| 00051f54 | ref:0001c501 | 保留引用 | | 0001c4f5-0001c501 |
| 00051f58 | ref:0001c501 | 保留引用 | | 0001c4f5-0001c501 |
| 00051f58 | ref:0001c503 | 刪除引用 | | 0001c4f5-0001c503 |
| 00051f75 | ref:0001c512 | 保留引用 | | 0001c504-0001c512 |
| 00051f79 | ref:0001c512 | 保留引用 | | 0001c504-0001c512 |
| 00051f79 | ref:0001c514 | 刪除引用 | | 0001c504-0001c514 |
| 00051f96 | ref:0001c77a | 保留引用 | | 0001c76e-0001c77a |
| 00051f9a | ref:0001c77a | 保留引用 | | 0001c76e-0001c77a |
| 00052006 | ref:0001cd38 | 保留引用 | | 0001cd2c-0001cd38 |
| 0005200a | ref:0001cd38 | 保留引用 | | 0001cd2c-0001cd38 |
| 0005200a | ref:0001cd3a | 刪除引用 | | 0001cd2c-0001cd3a |
| 00051f8d | ref:0001199c | 刪除引用 | | 0001198a-0001199c |
| 00051f8d | ref:0001712d | 刪除引用 | | 0001711b-0001712d |
| 00051f8d | ref:0001d890 | 刪除引用 | | 0001d87e-0001d890 |
| 00051f8d | ref:0001d95c | 刪除引用 | | 0001d94a-0001d95c |
| 00051f8d | ref:0001d9ec | 刪除引用 | | 0001d9da-0001d9ec |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_animate_spell_overlay_blink:frame_idx | 0x7 | 1 | sizeof(data_fd2_animation_spell_overlay_blink_color_base_table) | 0001cd2c-0001cd3a | REP MOVSD 的次數：30 byte 表長的 dword 部分（7×4），餘 2 byte 由 0x1CD3A 的 MOVSW 補；src/ 是 memcpy 的長度，寫成整張表的 sizeof。用途欄的 frame_idx 是暫存器重用，與畫格無關 |
| local:fd2_calc_magic_damage:result | 0x1c | 1 | sizeof(data_fd2_battle_job_magic_resist_table) / sizeof(int32) | 0001c76e-0001c77a, 0001c7ab | REP MOVSD 的次數：複製 0x70 byte 區域陣列初值的 dword 數，等於表的項數。src/ 直接索引全域表、沒有這段複製，src/ 不必改寫；與 JOB_COUNT 沒有 asm 上的關聯 |
| local:fd2_field_menu_status_save_load_quit_dispatch:input_or_text_id | 0x4 | 1 | sizeof(data_fd2_ui_field_status_save_load_quit_menu_template) / sizeof(int32) | 00019e07-00019e15 | REP MOVSD 的次數：複製 16 byte 區域陣列初值的 dword 數，等於表的項數。src/ 逐項指定、沒有這段複製，src/ 不必改寫 |
| local:fd2_item_command_menu_dispatch:result_or_iter | 0x4 | 1 | sizeof(data_fd2_ui_item_command_menu_template) / sizeof(int32) | 0001bbf1-0001bbff | REP MOVSD 的次數：複製 16 byte 區域陣列初值的 dword 數，等於表的項數。src/ 逐項指定、沒有這段複製，src/ 不必改寫 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0001996b:R | data_fd2_dialog_prompt_expand_template[0] | 拆表後 0x51EED 是新表的第 0 項（原紀錄寫成舊表的第 2 項） |
| M:0001996c:R | data_fd2_dialog_prompt_expand_template[1] | 拆表後 0x51EF1 是新表的第 1 項（原紀錄寫成舊表的第 3 項） |
| M:0001cd38:R | data_fd2_animation_spell_overlay_blink_color_base_table | 表改名；整段複製的前 28 byte |
| M:0001cd3a:R | data_fd2_animation_spell_overlay_blink_color_base_table | 表改名；整段複製的最後 2 byte（+0x1C、+0x1D） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0001996b:R | data_fd2_dialog_prompt_expand_template[0] | 拆表後 0x51EED 是新表的第 0 項（原紀錄寫成舊表的第 2 項） |
| M:0001996c:R | data_fd2_dialog_prompt_expand_template[1] | 拆表後 0x51EF1 是新表的第 1 項（原紀錄寫成舊表的第 3 項） |
| I:00019e07:1 | sizeof(data_fd2_ui_field_status_save_load_quit_menu_template) / sizeof(int32) | REP MOVSD 的次數：複製 16 byte 區域陣列初值的 dword 數，等於表的項數。src/ 逐項指定、沒有這段複製，src/ 不必改寫 |
| I:0001bbf1:1 | sizeof(data_fd2_ui_item_command_menu_template) / sizeof(int32) | REP MOVSD 的次數：複製 16 byte 區域陣列初值的 dword 數，等於表的項數。src/ 逐項指定、沒有這段複製，src/ 不必改寫 |
| I:0001c76e:1 | sizeof(data_fd2_battle_job_magic_resist_table) / sizeof(int32) | REP MOVSD 的次數：複製 0x70 byte 區域陣列初值的 dword 數，等於表的項數。src/ 直接索引全域表、沒有這段複製，src/ 不必改寫；與 JOB_COUNT 沒有 asm 上的關聯 |
| I:0001cd2c:1 | sizeof(data_fd2_animation_spell_overlay_blink_color_base_table) | REP MOVSD 的次數：30 byte 表長的 dword 部分（7×4），餘 2 byte 由 0x1CD3A 的 MOVSW 補；src/ 是 memcpy 的長度，寫成整張表的 sizeof。用途欄的 frame_idx 是暫存器重用，與畫格無關 |
| M:0001cd38:R | data_fd2_animation_spell_overlay_blink_color_base_table | 表改名；整段複製的前 28 byte |
| M:0001cd3a:R | data_fd2_animation_spell_overlay_blink_color_base_table | 表改名；整段複製的最後 2 byte（+0x1C、+0x1D） |
