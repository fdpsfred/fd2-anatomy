# 93: 改用 WPP386（八）：時序規格全部重跑

Status: resolved
Blocked by: 89

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步。`tests/timing/` 的每一份規格以 `tools/timing/timing.py` 重拍快照並計數（`--sides orig,rebuild`），用到補拍快照的規格先以 `tools/state_snap/` 通過狀態檢查。

風險在時序敏感的一般 C 函式：關卡是「同一指紋的指令數與字串重複次數等於原版」，換編譯器後指令數可能改變。不符的函式依原版 asm 改寫到相符（改寫照 `verification.md`「不經合併佇列的改動」過關），不放寬關卡、不改規格去遷就。手寫組語函式的組語版是內嵌組語，預期不變。

context 不夠用時：把已通過的規格與還沒處理的函式記在本票 Comments 後停下，下一個 session 續做同一張票。

## Acceptance criteria

- [x] 換編譯器之前計數與原版相等的每一份規格，`timing.py count` 結束碼 0（7 份）；之前就不相等、等第 64 張改寫的 3 份不在本票範圍（使用者的決定，見 Comments）
- [x] 為了相符而改寫的函式各自過了完整路徑的關卡，baseline 隨之更新

## Comments

- 完成。10 份規格以改寫後的建置全部重跑（`timing.py snap` 重拍 30 章兩種快照、`state_snap.py take` 重拍三份補拍快照，都通過狀態檢查；各指令以獨立的 process 執行）：

  | 規格 | 比對的邊 | 結果 |
  | --- | --- | --- |
  | `save_compute_checksum` | `orig,rebuild` | 30 種指紋全部相等 |
  | `save_crypt_buffer` | `orig,rebuild` | 60 種全部相等 |
  | `apply_palette_remap_run` | `orig,rebuild` | 300 種全部相等 |
  | `dialog_pixel_blits` | `orig,rebuild` | 三個繪製函式 22 次呼叫、`fd2_decode_dialog_pixel_byte` 18031 種全部相等 |
  | `blit_animated_tile_at_pos` | `orig,rebuild` | 改寫後 10430 種全部相等（見下） |
  | `ani_decode` | `orig,asm` | 分派函式 289 格與 6 個區塊處理函式全部相等 |
  | `composite_battle_frame` | `orig,asm` | `passthrough` 2168 種、`remap` 349 種、`rle_blit_sprite` 293 種全部相等 |
  | `close_settings_dialog_with_slide` | `orig,rebuild` | 不相等（換編譯器之前就不相等） |
  | `animate_dialog_page_advance_collapse` | `orig,rebuild` | 不相等（同上） |
  | `animate_chapter_intro_dialog_wings` | `orig,rebuild` | 不相等（同上） |

- `ani_decode` 與 `composite_battle_frame` 追蹤的函式在 src/ 還只有可攜 C 版，依 `tests/timing/_index.md` 以試做組語版（`proto_asmalign_build.py asm`，在 WPP386 下建置成功）當 `asm` 邊比對；以 `rebuild` 邊比對不相等是預期的，等第 63 張寫出組語版。
- 換編譯器之前相等、之後變成不相等的只有 `fd2_blit_animated_tile_at_pos`（0x12AC6）：這次比到的三種不相等是每次呼叫 53／87／88 條，原版 54／89／90 條。依原版 asm 改寫兩個運算式：圖塊編號在 16 位元上遮罩後才擴展（`(uint16)` 轉型，0x12B47 的 `MOV AX`／`AND AH,3`／`MOVZX`）；圖塊影像位址把圖塊表起點寫在加號右邊（0x12B74 的 `MOV EBX`／`MOV ECX,[EBX+EAX*4+0xA]`／`ADD ECX,EBX`）。完整路徑的關卡：建置 0 警告、組語逐條比對通過；機器碼比對只有這一個函式不同、資料相同；靜態 review 紀錄更新後點名 `failures 0`；整局差分 `ch13_town` 3/3 一致，改變的 8 個區塊中從 0x12B74 起的那一個沒有被執行到（案例集沒有走到，由靜態 review 負責；時序規格的 89／90 條路徑有經過它）；golden 4 個進入它的場景與傷害公式 oracle PASS；單元測試不在範圍（`SKIP`）；不是計算類函式，不做第 2 層。baseline 已更新。
- 三份不相等的規格追蹤的函式（`fd2_close_settings_dialog_with_slide`、`fd2_restore_dialog_area_from_buffer`、`fd2_animate_dialog_page_advance_collapse`、`fd2_animate_chapter_intro_dialog_wings`）還沒有逐函式改寫，第 62 張以 WCC386 建置實測時就不相等（重建版 105,712／587,681／67,692 條），換成 WPP386 後離原版更遠（114,066／約 603,000／75,980 條，原版 90,576／198,858／52,201 條），已交接給[第 64 張](64-phase3-timing-sensitive-c.md)。使用者的決定（2026-12-09）：留給第 64 張，本票的驗收條件改成只管換編譯器之前相等的規格。WPP386 建置下的數字已記在第 64 張 Comments。
