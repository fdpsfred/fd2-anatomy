# tests/timing/snap — 補拍狀態快照的規格

`tools/state_snap/` 的補拍規格：計時快照（30 章「待命」與「顯示移動範圍」）呼叫不到的函式，從這裡的規格拍出的狀態快照出發。同一個情境的函式共用一份；計數規格（`tests/timing/`）以 `snapshot tests/timing/snap/<規格>.md` 引用。格式、狀態檢查與哪些等待能穩定見 `tools/state_snap/spec.md`。

| 規格 | 情境 | 檢查點 | 用它的計數規格 |
| --- | --- | --- | --- |
| `battle_field_menu.md` | CH02 戰場，空格按 `Enter` 開出的指令選單 | 穩定 | `close_settings_dialog_with_slide.md` |
| `battle_march_prompt.md` | CH02 戰場，指令選單「出擊」的是／否確認框 | 不穩定（確認框等待時抽亂數） | `animate_dialog_page_advance_collapse.md`、`dialog_pixel_blits.md`、`dialog_yes_no_prompt_loop.md` |
| `town_shop_menu.md` | CH02 城鎮，武器店的四向選單 | 不穩定（商店選單等待時抽亂數） | `animate_chapter_intro_dialog_wings.md`、`animate_money_decrement.md`、`animate_money_increment.md`、`blit_money_digit_sprite.md` |
| `town_shop_menu_ch10.md` | CH10 城鎮（隊伍 11 人），武器店的四向選單 | 不穩定（商店選單等待時抽亂數） | `party_roster_grid.md` |

```
python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md
python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md
```
