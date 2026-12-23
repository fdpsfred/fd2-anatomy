# 轟雷術施放演出（五槽圓環）的逐次呼叫計數

`fd2_tick_summon_anim_variant_c_5slot_radial`（`src/anim/anisummn.c`）是施放演出處理函式表 0x523B9 的第 6 項，`fd2_play_spell_cast_sequence` 每個畫格呼叫它兩次（後方層與前方層），畫完整個畫面後只等 1 個 BIOS tick，所以它的指令數計入畫格時間。計時快照都不在施法演出中，因此從 CH02 待命快照直接呼叫。

呼叫照 `fd2_play_spell_cast_sequence` 施放一次的順序與引數：階段 0 一次，1、2 交替 7 次，3 一次，4、5 交替 12 次，6 一次，7、8 交替 7 次。階段 5 的次數涵蓋畫格計數的每個值與附加效果由開始到結束；第二次階段 3 是第二個目標，鎖定旗標已設，直接回傳（0x26EF5）。階段 0、3、6 傳工作區起點與列距 0x140，其餘傳工作區加 0x4BA0（`SPELL_CAST_VIEW_OFFSET`）與列距 0x280。精靈表是 FDOTHER.DAT 的轟雷術精靈，我方施法者 0x20、敵方施法者 0x21，工作區用測試緩衝區 2。施法者先是 0 號單位（不是 `TEAM_ENEMY`），再是 11 號單位（`TEAM_ENEMY`：後方層不畫、前方層畫全部五槽，0x270B8、0x271C1）。

`__CHP` 與 `fd2_blit_indexed_sprite` 照常執行並計入。0x271DF 的 `i != 5` 永遠成立，沒有輸入能走到另一邊。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `cos`、`sin` | `EAX` 設為 0（回傳的 double 在 EDX:EAX，EDX 維持呼叫前的值） | 0x26FBB、0x2700D 呼叫的 CRT 數學函式，內部以 `FCOS`、`FSIN` 計算（0x3C7C5），模擬器沒有實作。兩邊連結的是同一個數學庫。回傳值只決定精靈的座標，不影響走哪條路徑與繪圖的指令數（`fd2_blit_indexed_sprite` 不裁切）；座標換算（`FILD`～`FISTP`、`__CHP`）照常執行 |
| `fd2_play_sfx_with_handle`、`fd2_play_sfx_sample_from_bank` | 無 | 0x26EC7、0x26F5F、0x272A4 與 0x271EE 播放音效，進入 AIL 音效程式庫，屬於別的單位；不寫本函式讀的狀態，回傳值不讀 |

指紋：

| 項目 | 理由 |
| --- | --- |
| 施法者索引 | 選出的單位的隊伍決定位移表的改寫與畫哪些槽（0x26E94、0x27053、0x2713A） |
| 精靈表、目的位址（換成與佈局無關的記號）與列距 | 精靈表決定繪圖的工作量；目的位址與列距只影響像素的位置 |
| 階段 | 每個分支都由它決定（0x26EB4 起） |
| 半徑／精靈索引 0x54095、鎖定旗標 0x54096 | 圓環座標的乘數（0x26FCF、0x27021）；階段 3 只在旗標為 0 時初始化（0x26EEC） |
| 畫格計數 0x5407C 的 20 bytes、附加效果 0x54090 的 5 bytes | 決定畫哪個精靈、播不播音效、是否歸 0 與附加效果（0x271A4、0x2722D、0x2727F、0x27201） |

```timing
snapshots idle 2
dat fd2_game_files/FDOTHER.DAT 0x20 buf0
dat fd2_game_files/FDOTHER.DAT 0x21 buf1
# caster 0: not on TEAM_ENEMY
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2 0x140 0
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2 0x140 3
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2 0x140 3
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2 0x140 6
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 0 buf0 buf2+0x4ba0 0x280 8
# caster 11: on TEAM_ENEMY
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2 0x140 0
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 1
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 2
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2 0x140 3
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2 0x140 3
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 4
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 5
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2 0x140 6
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 7
call fd2_tick_summon_anim_variant_c_5slot_radial 11 buf1 buf2+0x4ba0 0x280 8
stub cos eax=0
stub sin eax=0
stub fd2_play_sfx_with_handle
stub fd2_play_sfx_sample_from_bank
track fd2_tick_summon_anim_variant_c_5slot_radial arg0:v arg1:a arg2:a arg3:v arg4:v mem:data_fd2_battle_summon_anim_variant_c_angle_accumulator+0:1 mem:data_fd2_battle_summon_anim_variant_c_swap_done_latch+0:1 mem:data_fd2_battle_summon_anim_variant_c_5slot_frame_counter_array+0:20 mem:data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array+0:5
```
