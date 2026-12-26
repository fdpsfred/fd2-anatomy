# 整體架構

炎龍騎士團二代是 32 位元的 DOS 程式，以 Watcom C/C++ 編譯，靠 DOS/4GW 在保護模式下執行。畫面使用 VGA mode 13h
（320×200、256 色），音樂與音效由連結進執行檔的 Miles 音效程式庫（AIL）播放。

本檔說明程式從啟動到結束的流程，以及每個單位的資料 `runtime_char`。各系統的文件見 [`_index.md`](_index.md)，
編譯器的判定見 [`original_compiler.md`](../rebuild_info/original_compiler.md)。

## 記憶體配置

執行檔分成三個區段，本專案的位址都以 Ghidra 中的這個配置為準：

| 區段 | 範圍 | 內容 |
|---|---|---|
| `.object1` | 0x10000～0x4EBD8 | 全部的程式碼。遊戲、Watcom 執行期程式庫與 AIL 的函式都在這裡 |
| `.object2` | 0x50000～0x556AF | 字串、大部分的全域變數與較小的表，最後 4 KB 是堆疊 |
| `.object3` | 0x60000～0x634D1 | 道具、法術、敵人、角色等主要資料表，以及少數全域變數 |

- 各區段的細部排列見 [`le_layout.md`](../rebuild_info/link/le_layout.md)。
- 一個函式屬於遊戲還是程式庫不能只看位址，判別方式見 [`pool_classification.md`](../rebuild_info/equivalence/pool_classification.md)。
- 每張資料表的位址與存取函式見 [table.md](table.md)，欄位與數值見 [`assets/tables/`](../assets/tables/_index.md)。

## 啟動

執行檔的進入點是 Watcom 執行期程式庫的 `_cstart_` @ 0x3C964，到 `main` 之前都是程式庫的程式：

1. `_cstart_` 判斷 DOS extender 的種類，取得命令列與環境變數，並把沒有初值的全域變數清成 0（0x3CB52～0x3CB6C）。
2. `__InitRtns` @ 0x45D9A 執行程式庫的初始化函式。
3. `__CMain` @ 0x45D4B 呼叫 `main`；`main` 返回後以 `exit` 結束程式。

`main` @ 0x25BF4 在 `src/life/main.c`，先做一次性的準備：

1. 啟動 AIL，安裝音樂與音效的驅動程式，見 [audio.md](audio.md#啟動時的準備)。
2. 載入整個執行期間都要用的資源：FDOTHER.DAT 的第 0x1F 筆與第 1～6 筆，以及 FDTXT.DAT 的第 0 筆。各筆的內容見
   [fdother.md](../resource_info/fdother.md) 與 [fdtxt.md](../resource_info/fdtxt.md)。
3. 配置三塊記憶體：

   | 指標 | 位址 | 大小 | 用途 |
   |---|---|---|---|
   | `data_fd2_chapter_event_state_ptr` | 0x53AD5 | 0x20 | 章節事件的狀態，見 [field.md](field.md#章節事件狀態) |
   | `data_fd2_graphics_work_area_ptr` | 0x53A49 | 0x25680 | 合成畫面的工作區，見 [gfx.md](gfx.md#工作區) |
   | `data_fd2_shared_menu_party_roster_buffer_ptr` | 0x53BF7 | 0xA00 | 隊伍名單，32 筆 `runtime_char` |

4. 以 INT 10h 切換到 mode 13h。
5. 推進亂數產生器，見 [battle.md](battle.md#亂數產生器-rng)。

## 主流程

準備完成後，`main` 執行兩層迴圈：

1. 外層播放標題音樂，呼叫 `fd2_main_menu_dispatcher` @ 0x25EBB 顯示標題畫面，並依選項開始遊戲。各選項做什麼見
   [save.md](save.md#標題選單)。在 LOAD 的存檔欄位選單取消時，重新執行外層。
2. 內層反覆呼叫 `fd2_game_main_loop` @ 0x117E7，每次返回後檢查戰鬥結束碼。戰鬥繼續，或過關後進入下一章時，
   留在內層；戰敗時回到外層的標題畫面。結束碼的值與各自的處理見 [field.md](field.md#章節的流程)。

   戰鬥中的操作見 [ui_menu.md](ui_menu.md)，回合的進行見 [field.md](field.md#回合的順序與回合數)。

玩家在戰場選單或章節之間的選單選擇離開遊戲時，兩層迴圈都結束。`main` 關閉 AIL、切回文字模式（mode 3），然後返回。

## 單位資料 `runtime_char`

我方、友軍與敵方的每個單位都用同一種 0x50 bytes 的紀錄，定義在 `src/include/common.h`。有兩個陣列使用它：

| 陣列 | 指標 | 使用中的筆數 | 容量 |
|---|---|---|---|
| 戰場單位 | `data_fd2_battle_runtime_char_array_ptr` @ 0x53A45 | `data_fd2_battle_runtime_char_count` @ 0x53BEB | 96 筆 |
| 隊伍名單 | `data_fd2_shared_menu_party_roster_buffer_ptr` @ 0x53BF7 | `data_fd2_shared_menu_party_member_count` @ 0x53BFB | 32 筆 |

- 戰場單位包含三方的單位，陣亡的也算在內。最前面的 `data_fd2_battle_party_slot_count` @ 0x53BE7 筆保留給我方，從隊伍名單複製；
  沒有角色可放的格子清成 0 並標記為陣亡（0x10B06～0x10B13）。之後出場的單位依序接在後面。
- 兩個陣列加入新的一筆時都不檢查容量（0x1100B、0x1144C）。
- 戰鬥的結果由 `fd2_save_runtime_char_to_template` @ 0x11506 依 `char_id` 寫回隊伍名單。
- 在城鎮設施與出戰編成畫面中，`fd2_enter_town_facility` 與 `fd2_chapter_transition_menu` 讓戰場單位的指標暫時指向隊伍名單，
  離開後設成 0（0x2CCCC～0x2CCDB、0x2D161～0x2D170、0x2D190～0x2D195、0x2D30A）。讀取戰場單位的函式這時讀到的是名單。

| 位移 | 欄位 | 內容 |
|---|---|---|
| +0x00 | `pos_x` | 所在格子的 x |
| +0x01 | `pos_y` | 所在格子的 y |
| +0x02 | `sprite_slot` | 地圖小圖在快取中的編號，見 [rsrc.md](rsrc.md#地圖小圖快取) |
| +0x03 | `facing` | 面向：0 下、1 左、2 上、3 右 |
| +0x04 | `walk_phase` | 走向下一格時的畫格，從 1 起算；0 是站著 |
| +0x05 | `flags` | 0x01 陣亡、0x04 不能行動、0x80 本回合已行動。沒有程式設定 0x04，只有檢查，見 [cut_content/units.md 的 C055](../cut_content/units.md#c055-從來不會出現的不能行動狀態) |
| +0x06 | `team` | 0 敵方、1 友軍、2 我方 |
| +0x07 | `form_id` | 目前形態的編號，轉職時改變。用來選頭像、地圖小圖、成長資料與等級上限 |
| +0x08 | `char_id` | 角色或單位的編號，轉職時不變。用來顯示名稱與尋找角色 |
| +0x09 | `reserved_09` | 出場時寫 0，沒有自己的用途，見 [cut_content/units.md 的 C093](../cut_content/units.md#c093-角色資料裡一個永遠是-0-的欄位)。單位沒有裝備武器時，這個 byte 可能被當成武器的道具編號讀出，見 [battle.md](battle.md#沒有武器的單位) |
| +0x0A | `inventory[8]` | 道具欄 8 格，每格是旗標與道具編號各 1 byte。旗標 0x40 是裝備中，0x80 是空格 |
| +0x1A | `spells_known_bitmap[5]` | 會的法術，每個法術 1 位元：第（編號 ÷ 8）個 byte 的第（編號 mod 8）位元 |
| +0x1F | `race_id` | 種族編號，見 [races.md](../assets/races.md) |
| +0x20 | `job_id` | 職業編號，見 [jobs.md](../assets/jobs.md) |
| +0x21 | `level` | 等級，轉職後從 1 重新開始 |
| +0x22 | `status_turns[6]` | 六種狀態剩餘的回合數，0 是沒有該狀態。依序是攻擊力提升、防禦力提升、速度提升、中毒、麻痺、封咒 |
| +0x28 | `reserved_28[9]` | 沒有用到，只隨整筆資料一起複製，見 [cut_content/units.md 的 C104](../cut_content/units.md#c104-角色資料中間一段沒有使用的空位) |
| +0x31 | `drop` | 陣亡時的掉落物，種類 1 byte、參數 2 bytes。種類是 0 道具、1 金錢、2 事件、3 對話、0xFF 沒有，見 [battle.md](battle.md#掉落物) |
| +0x34 | `ai_class` | 低 4 位元是 AI 類別，0x40 與 0x80 是旗標，見 [battle.md](battle.md#ai-類別) |
| +0x35 | `ai_param1` | AI 類別 3、9 要接近的角色編號，或類別 4、7、10 的目的地 x |
| +0x36 | `ai_param2` | AI 類別 4、7、10 的目的地 y |
| +0x37 | `base_ap` | 攻擊力，不含裝備與狀態。這一欄與下一欄都是 2 bytes、有正負號 |
| +0x39 | `base_dp` | 防禦力，不含裝備與狀態 |
| +0x3B | `move_range` | 移動力，有些職業轉職時會增加 |
| +0x3C | `exp` | 經驗值，滿 100 升一級。我方角色新加入時是 0，不滿 100 的部分會留到之後；友軍與敵方是 0xFF |
| +0x3D | `ai_tile_event` | AI 類別 5 要去拿的寶物編號 |
| +0x3E | `base_dx` | 速度，不含裝備與狀態，2 bytes、有正負號 |
| +0x40 | `hp_current` | 目前的 HP。從這一欄到最後都是 2 bytes |
| +0x42 | `hp_max` | HP 上限 |
| +0x44 | `mp_current` | 目前的 MP |
| +0x46 | `mp_max` | MP 上限 |
| +0x48 | `ap` | 攻擊力，含裝備與狀態 |
| +0x4A | `dp` | 防禦力，含裝備與狀態 |
| +0x4C | `hit` | 命中：`base_dx` 加裝備的命中，再加速度提升的 15 |
| +0x4E | `evade` | 迴避：`base_dx` 加裝備的迴避，再加速度提升的 15 |

最後四欄由 `fd2_recalculate_combat_stats` @ 0x1B750 從前面的欄位與裝備算出；隊伍名單使用
`fd2_recompute_runtime_char_total_stats` @ 0x1145A，不計入狀態。出場時各欄的來源見 [battle.md](battle.md#出場數值的計算)。

友軍與敵方的 `exp` 已經超過 100，所以只要被加上經驗值就會立刻升級。原版有一個 bug 會走到這個情形，見 [known_bugs.md](known_bugs.md)。
