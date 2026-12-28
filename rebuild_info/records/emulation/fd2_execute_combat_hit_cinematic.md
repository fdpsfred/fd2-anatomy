# fd2_execute_combat_hit_cinematic

判斷者：agent

## 輸入

- 第 1 個參數（攻擊方的角色索引，0x29435-0x2944F 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`）：0～20。函式讀它的隊伍（0x29536、0x29A9D、0x29B8D，決定左右半邊、繪製先後與震動方向），並傳給 fd2_calculate_combat_hit_outcome（0x294C8）。
- 第 2 個參數（防守方的角色索引，0x29453-0x29466）：0～20。函式讀它的 HP（0x294AD）、寫它的 HP（0x2975A），並傳給 fd2_calculate_combat_hit_outcome。兩個參數取全部組合（含自己打自己）；CH02 的 0～4 是隊伍 2、5～10 是隊伍 1、11～20 是隊伍 0（TEAM_ENEMY），三種隊伍互為攻守，兩種震動方向（0x2980F 的 `ADD` 與 0x29AE3 的 `SUB`）都走到。打倒與沒打倒（0x29B4C 的 `JNZ`：防守方 HP 為 0 就不再出手）沿用 fd2_calculate_combat_hit_outcome 規格的單位組合：CH02 的 0、2、3、4 打 11～20 會打倒，1 與 5～10 打不倒。
- 攻擊方的特效武器：以 `patch` 把四個單位的第 0 格改成裝備中的特效武器，與 `fd2_calculate_combat_hit_outcome` 的規格相同（11 號中毒 30%、12 號暴擊加成 80、13 號連擊、14 號中毒 10%），讓輸出的中毒（0x2989D）、暴擊（0x2992A）與連擊（0x294DA：第一次連擊加一次出手，0x294D0 的旗標限一次）都走到；4 號的角色編號改成 0x1C 同該規格。
- 第 3 個參數（攻擊方的姿勢表，`arg buf`）：以 `patch` 寫一張 4 個姿勢的表。+0 姿勢數 4、+1 前導場景 1、+2 第一段姿勢數 1，+8 起的位移 0x20、0x28、0x30、0x38。四個姿勢（+4 種類、+5 音效、+6 停留子畫格數、+7 旗標）：
  - 0：種類 0、音效 1、停留 2、旗標 0——第一段，走前導場景迴圈（0x295C3-0x295F3 或 0x2969F-0x296CF，依攻擊方隊伍）與水平捲動過場（0x2961A 或 0x296FD）。
  - 1：種類 1、音效 2、停留 3、旗標 1——命中姿勢，繪製順序位元為 1（0x297D5、0x29839、0x29AA9、0x29B0D 兩種順序都走到）。
  - 2：種類 2、音效 0、停留 1、旗標 0——命中姿勢但沒有音效（0x29791、0x297A0 的 `JZ` 成立）。
  - 3：種類 1、音效 3、停留 2、旗標 0——最後一個命中姿勢，種類是 ANIM_FRAME_KIND_IMPACT，中毒與暴擊的閃光（0x29882-0x299BE）在它的每個子畫格執行。
  命中姿勢 3 個，所以 HP 分三次扣（0x2972A-0x29738 的有號乘除，除數 3）。前導場景值 1 讓兩次出手之間走 0x29B66 之後的重畫與水平捲動過場（`== 1`），也讓 0x29A52 把縱向位移設 0；前導場景為 0 的路徑（縱向位移取 `shake_y`）只改變替身的參數，由靜態 review 負責。
- 第 4 個參數（防守方的姿勢表，`arg buf`）：2 個姿勢，+8 起的位移 0x10、0x18，停留 1 與 2。防守方姿勢的計數在 0x299C1-0x29A19 走過歸 0 與繞回。
- 第 5～8 個參數（工作區、背景、地形底座圖、音效庫）：0。函式只把它們（或加上位移）傳給替身與 `memset`，自己不讀寫其內容。
- 亂數（fd2_advance_rng_state，0x2946A 抽一次決定是否加一次出手，其餘由 fd2_calculate_combat_hit_outcome 抽）：種子 0～31，有餘數小於 3 的種子（0x2947B 成立，兩次出手）。
- `data_fd2_battle_scripted_cinematic_mode_or_terrain_idx` 以 `patch` 設成 0（非腳本模式；0x294A0、0x294EF、0x2975E、0x29B27 讀）：腳本模式下函式讀的是沒有寫入的框架槽（0x2973C、0x29C81），這個路徑由靜態 review 與整局差分負責。
- 起始快照：CH02 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（攻守雙方的基底）、`data_fd2_battle_tile_map_ptr` 與 `data_fd2_tile_attribute_table_ptr`（fd2_calculate_combat_hit_outcome 的地形修正讀）。
- 回傳值：最後一個命中姿勢之後的防守方 HP（0x29C81 讀 0x58 槽），比 32 位元；呼叫端只測非 0（0x28EA2），但規格比全部位元。其他結果寫在防守方 `runtime_char` +0x40 與 fd2_calculate_combat_hit_outcome 寫的欄位、亂數種子，由遊戲資料寫入的比對涵蓋。

## 替身

全部只產生畫面、聲音或等待，不寫遊戲資料；兩邊的呼叫順序由比對檢查。

| callee | 受測函式中的呼叫位址 | 不影響比對的理由 |
| --- | --- | --- |
| fd2_blit_rectangle | 0x29573、0x295AD、0x29649、0x29689、0x2987A、0x29A91、0x29BB7、0x29C37 | 在工作區、背景與 VGA 畫面之間複製像素 |
| fd2_blit_indexed_sprite | 0x29588、0x29661、0x297EB、0x29831、0x2984C、0x29ABF、0x29B05、0x29BD6、0x29C50 | 把姿勢圖畫進工作區 |
| fd2_wait_n_bios_ticks | 0x295BA、0x29696、0x29A30 | 等 BIOS tick |
| fd2_play_sfx_with_handle | 0x295EB、0x296C7、0x297C0 | 播音效 |
| fd2_animate_bg_scroll_right_transition | 0x2961A、0x29C74 | 水平捲動過場的畫面 |
| fd2_animate_bg_scroll_left_transition | 0x296FD、0x29C01 | 水平捲動過場的畫面 |
| fd2_render_mini_char_status_panel_by_team | 0x29775 | 只讀單位的 +0x06 與章節編號選圖，以 0x18C6D 畫進第 1 個參數（背景）（0x2A289-0x2A2E7） |
| memset | 0x2952A、0x29B81 | 清工作區（參數 0） |
| outp | 0x298AF-0x299AF 共 16 處 | 寫 VGA DAC 埠 |
| delay | 0x298E6、0x29973、0x299B9 | 等待 |

每章 21 × 21 × 32 = 14112 次執行。

```emu
function fd2_execute_combat_hit_cinematic
returns value
snapshots 2
arg 0-20
arg 0-20
arg buf
arg buf
arg 0
arg 0
arg 0
arg 0
seed 0-31
patch buf2+0=040101000000000020000000280000003000000038000000
patch buf2+0x24=00010200
patch buf2+0x2c=01020301
patch buf2+0x34=02000100
patch buf2+0x3c=01030200
patch buf3+0=02000000000000001000000018000000
patch buf3+0x14=00000100
patch buf3+0x1c=00000200
patch data_fd2_battle_scripted_cinematic_mode_or_terrain_idx+0=00000000
patch *data_fd2_battle_runtime_char_array_ptr+0x37a=400e   # unit 11 slot 0: equipped 0x0E (poison, 30%)
patch *data_fd2_battle_runtime_char_array_ptr+0x3ca=402b   # unit 12 slot 0: equipped 0x2B (critical bonus 80)
patch *data_fd2_battle_runtime_char_array_ptr+0x41a=4047   # unit 13 slot 0: equipped 0x47 (double attack)
patch *data_fd2_battle_runtime_char_array_ptr+0x46a=4004   # unit 14 slot 0: equipped 0x04 (poison, 10%)
patch *data_fd2_battle_runtime_char_array_ptr+0x148=1c     # unit 4: char_id 0x1C
stub fd2_blit_rectangle
stub fd2_blit_indexed_sprite
stub fd2_wait_n_bios_ticks
stub fd2_play_sfx_with_handle
stub fd2_animate_bg_scroll_right_transition
stub fd2_animate_bg_scroll_left_transition
stub fd2_render_mini_char_status_panel_by_team
stub memset
stub outp
stub delay
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_battle_tile_map_ptr
owner data_fd2_tile_attribute_table_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
pointer data_fd2_tile_attribute_table_ptr+0
```
