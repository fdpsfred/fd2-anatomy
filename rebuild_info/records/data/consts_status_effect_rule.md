# consts_status_effect_rule
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

狀態效果規則的數值。本單位沒有資料項目，只有立即數：速度增益狀態（`runtime_char.status_turns[STATUS_DX_UP]`，+0x24）給的固定加成 15。寫成一個列舉，放在 `src/include/common.h`（`runtime_char` 與 `enum status_slot` 所在的共用 header；用到這個值的程式分屬 src/battle/ 與 src/spell/ 兩個子系統），Ghidra category `/fd2/common`。

### enum status_effect_rule

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `STATUS_DX_UP_BONUS` | 0xF（15） | 速度增益狀態存在時，命中（+0x4C `hit`）與迴避（+0x4E `evade`）各多出的固定量 |

4 處使用，每一處都讀過 asm：

| 位址 | 函式 | 怎麼用 |
| --- | --- | --- |
| 0x1B796 | fd2_recalculate_combat_stats | 0x1B786-0x1B78A 把 +0x3E `base_dx`（MOVSX word）存進 [ESP+4]；0x1B78E-0x1B794 讀 +0x24，不為 0 才執行 0x1B796 `ADD dword ptr [ESP+0x4],0xf`；0x1B79B-0x1B79F 把加完的值複製到 [ESP]。之後 [ESP] 只累加已裝備道具的 HT（0x1B7D6-0x1B7DA）並寫進 +0x4C（0x1B82D-0x1B830），[ESP+4] 只累加道具的 EV（0x1B7DD-0x1B7E1）並寫進 +0x4E（0x1B834-0x1B838 跳到 0x114FB）。所以命中與迴避兩個合計都多 15 |
| 0x22A47 | fd2_cast_speed_boost_spell | 0x22A22-0x22A2E 讀 +0x24，為 0（還沒有速度增益）才往下：0x22A30-0x22A44 把亂數 %4 +2 寫進 +0x24，接著 `ADD word ptr [ESI+0x4c],0xf`，直接加到 `hit` |
| 0x22A4C | fd2_cast_speed_boost_spell | `ADD word ptr [ESI+0x4e],0xf`，直接加到 `evade` |
| 0x22A57 | fd2_cast_speed_boost_spell | `PUSH 0xf`，最後推入，成為 0x22A59 `CALL 0x1e0db`（fd2_show_damage_number）的第 1 個參數：畫面上顯示的增益量 |

- 四處是同一個數、同一條規則：施法當下 fd2_cast_speed_boost_spell 直接把 15 加到 `hit` 與 `evade` 並顯示 15；之後任何一次 fd2_recalculate_combat_stats 重算時，只要 +0x24 不為 0 就從 `base_dx` 重新加上同一個 15，兩邊的結果一致（施法時加的量 = 重算時加的量）。所以用同一個名稱。
- 以 `ADD` 加立即數 0xf 搜尋整個程式：遊戲規則的命中只有 0x1B796、0x22A47、0x22A4C 三處（其餘命中是 0x222FF、0x26422、0x2648B 的 `ADD EAX,0xf`，分別在 fd2_animate_warp_teleport_char 與 fd2_render_summon_aura_sprite_ring 兩個動畫繪製函式中，本單位沒有讀它們的 asm，也不是本單位的候選；以及 CRT 與 AIL 的對齊運算）。
- 0x22A57 不在本單位的候選中（它是 params_anim_anicombt 的候選，用途是 fd2_show_damage_number 的第 1 個參數）；它推入的就是這個增益量，由本單位認領，寫在「個別決定」，讓 4 處用同一個名稱。
- 名稱沿用 `enum status_slot` 的 `STATUS_DX_UP`（rebuild_info/records/data/runtime_char.md 定案的速度增益狀態），加 `_BONUS`。
- 攻擊力、防禦力增益的倍率不是立即數：fd2_recalculate_combat_stats 以 0x1B7F3、0x1B80E 的 `FMUL double ptr [0x5018d]` 乘上資料區的 double，那是資料項目，不屬於本單位（本單位只有 key 清單指派的立即數）。
- 各增益法術寫入剩餘回合的「亂數 %4 +2」（0x22A37 的 4、0x22A41 的 2）第 1 階段歸為 plain_value，不是本單位的候選，本單位不替它們命名。

## 型別、長度、邊界與依據

- `STATUS_DX_UP_BONUS` 是整數常數，依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成 `enum status_effect_rule`：它是加到數值欄位上的量，不是欄位的取值，所以沒有 `/* enum */` 註明，版面不受影響。Ghidra 端的 enum 由腳本取放得下的最小大小。
- 只用在加法與參數：0x1B796 是 32 bit 的 `ADD`（加到 int 區域變數），0x22A47、0x22A4C 是 16 bit 的 `ADD word ptr`（加到 uint16 欄位，環繞、沒有上限檢查），0x22A57 是 `PUSH`（fd2_show_damage_number 的第 1 個參數在 src/include/anim.h 是 uint32）。加法與推入的指令不受常數號性影響；換成 enum 常數後指令應相同，以關卡確認。
- 邊界：
  - fd2_recalculate_combat_stats 的條件是 +0x24 不為 0（0x1B792 `TEST EAX,EAX`、0x1B794 `JZ`），與剩餘回合數的大小無關。
  - fd2_cast_speed_boost_spell 只在 +0x24 為 0 時加（0x22A2C `TEST EDX,EDX`、0x22A2E `JNZ 0x229d8` 跳去顯示失敗），所以不會重複疊加。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的三組（`m:f:runtime_char.base_dx`、`m:f:runtime_char.evade`、`m:f:runtime_char.hit`，值都是 0xf，各 1 筆；位址 0x1B796、0x22A4C、0x22A47）：三筆都讀過 asm，是同一個增益量，寫成 `STATUS_DX_UP_BONUS`，見「決定」。runtime_char.md 的「交出的事項」沒有其他點名本單位的項目。

## 重大翻案

無。

## 交出的事項

- **params_anim_anicombt**：I:00022a57:0（fd2_cast_speed_boost_spell 0x22A57 `PUSH 0xf`，fd2_show_damage_number 的第 1 個參數）已由本單位認領成 `STATUS_DX_UP_BONUS`，該單位的「決定」或「個別決定」把這一筆寫成 `-`、說明以 `→ consts_status_effect_rule` 開頭。
- **第 36 張（逐函式改寫）**：
  - src/spell/spelleff.c fd2_cast_speed_boost_spell 的標頭註解仍用舊欄位名（`status_flags_block[0]`、`status_flags_block[3]`、`dx_current`、`stat4_current`）並寫「+15」「constant 0xF」，改寫時改用 `level`、`status_turns[STATUS_DX_UP]`、`hit`、`evade` 與 `STATUS_DX_UP_BONUS`（0x22A22、0x22A44-0x22A57）。
  - src/battle/battle.c fd2_recalculate_combat_stats 的標頭註解「Adds DX buff (+15)」改用 `STATUS_DX_UP_BONUS`；區域變數 `stat4_total` 是迴避合計（[ESP+4]，0x1B7DD-0x1B7E1、0x1B834），改名在改寫函式時處理。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動時以「函式名加原文」定位，只換本紀錄指明的字面值。

### 1. src/include/common.h

在 `enum status_slot` 的定義（結尾的 `};`）之後、`/* drop_record.kind: what a unit leaves behind when it dies */` 那一行之前插入（前後各空一行）：

```c
/* Status effect values. */
enum status_effect_rule {
    STATUS_DX_UP_BONUS = 0xF /* 15: added to both hit and evade while status_turns[STATUS_DX_UP] is not 0 */
};
```

### 2. src/battle/battle.c，fd2_recalculate_combat_stats

- 第 672 行：`dx_total = dx_total + 0xf;` → `dx_total = dx_total + STATUS_DX_UP_BONUS;`
- 不改：同檔 fd2_recompute_runtime_char_total_stats（沒有這個加成）與標頭註解。

### 3. src/spell/spelleff.c，fd2_cast_speed_boost_spell

- 第 910 行：`target_rc->hit = (uint16)(target_rc->hit + 0xf);` → `target_rc->hit = (uint16)(target_rc->hit + STATUS_DX_UP_BONUS);`
- 第 912 行：`(uint16)(target_rc->evade + 0xf);` → `(uint16)(target_rc->evade + STATUS_DX_UP_BONUS);`
- 第 913 行：`fd2_show_damage_number(0xf, 0x69, (uint32)target_id);` → `fd2_show_damage_number(STATUS_DX_UP_BONUS, 0x69, (uint32)target_id);`
- 不改：同一行的 0x69、標頭註解中的 0xF 與 +15。

### 4. 其他

- 兩個 .c 檔都 include `fd2.h`，由它帶入 `common.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `status_effect_rule`（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.base_dx | 0xf | 1 | STATUS_DX_UP_BONUS | 0001b78e-0001b79f, 0001b7d6-0001b7e1, 0001b82d-0001b838 | 速度增益狀態存在時加到 DX 基值的 15，命中與迴避兩個合計都多 15 |
| m:f:runtime_char.hit | 0xf | 1 | STATUS_DX_UP_BONUS | 00022a22-00022a2e, 00022a44, 00022a47 | 風行術生效當下直接加到命中的 15，與重算時的加成同一個量 |
| m:f:runtime_char.evade | 0xf | 1 | STATUS_DX_UP_BONUS | 00022a47, 00022a4c | 風行術生效當下直接加到迴避的 15，與重算時的加成同一個量 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022a57:0 | STATUS_DX_UP_BONUS | 不在候選中：風行術顯示的增益量，fd2_show_damage_number 的第 1 個參數，與加到命中、迴避的是同一個 15（0x22A47-0x22A59） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001b796:1 | STATUS_DX_UP_BONUS | 速度增益狀態存在時加到 DX 基值的 15，命中與迴避兩個合計都多 15 |
| I:00022a47:1 | STATUS_DX_UP_BONUS | 風行術生效當下直接加到命中的 15，與重算時的加成同一個量 |
| I:00022a4c:1 | STATUS_DX_UP_BONUS | 風行術生效當下直接加到迴避的 15，與重算時的加成同一個量 |
| I:00022a57:0 | STATUS_DX_UP_BONUS | 不在候選中：風行術顯示的增益量，fd2_show_damage_number 的第 1 個參數，與加到命中、迴避的是同一個 15（0x22A47-0x22A59） |
