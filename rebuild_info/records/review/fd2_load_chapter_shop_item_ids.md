# fd2_load_chapter_shop_item_ids

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d392-0002d397 | src/rsrc/rsrc.c:691-692 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 out_buf，回傳值在 EAX（`watcom_abi.md`） |
| 0002d39c-0002d39f | src/rsrc/rsrc.c:691-697 | 行為相同 | 保存 EBX、ESI、EDI、EBP；區域變數都放在暫存器，沒有記憶體寫入 |
| 0002d3a0-0002d3a0 | src/rsrc/rsrc.c:699 | 行為相同 | list_len（EBP）預設 8，即 `CHAPTER_SHOP_ITEM_SLOTS` |
| 0002d3a5-0002d3b8 | src/rsrc/rsrc.c:700-702 | 行為相同 | 讀 `data_fd2_ui_town_menu_cursor`（0x5412B）的 dword 與 1（`TOWN_MENU_WEAPON_SHOP`）比相等，號性無關；相等時 list_len 改成 0xC（`CHAPTER_SHOP_WEAPON_SLOTS`）、list_offset（EDI）是 3（`weapon_shop_items` 的位移），跳到迴圈初始化 |
| 0002d3ba-0002d3c8 | src/rsrc/rsrc.c:703-704 | 行為相同 | 再讀一次同一個全域與 3（`TOWN_MENU_ITEM_SHOP`）比相等；相等時 list_offset 是 0xF（`item_shop_items` 的位移），list_len 維持 8 |
| 0002d3ca-0002d3ca | src/rsrc/rsrc.c:705-707 | 行為相同 | 其餘選項 list_offset 是 0x17（`mystery_shop_items` 的位移），list_len 維持 8 |
| 0002d3cf-0002d3d3 | src/rsrc/rsrc.c:709-710 | 行為相同 | count（ESI）與 i（EDX）清 0，跳到迴圈條件；list_len 至少 8，第一次條件恆成立 |
| 0002d3d5-0002d3df | src/rsrc/rsrc.c:716-717,710 | 行為相同 | 每次重新從入口 +4 讀 out_buf 進 EBX；EAX 仍是 0x2D3EB 算出的 src，再讀一次同一個 byte（src/ 的第二次 `*src`），寫到 out_buf[count]；count 與 i 各加 1。0xFF 只會結束迴圈，count 恆等於 i，寫入最多 list_len byte，不超過呼叫者 12 byte 的緩衝區 |
| 0002d3e0-0002d3e2 | src/rsrc/rsrc.c:710 | 行為相同 | `CMP EDX,EBP`／`JGE`：int 與 int 的有號比較，`i < list_len`；迴圈最多 list_len 次 |
| 0002d3e4-0002d3f6 | src/rsrc/rsrc.c:711-715 | 行為相同 | 每次重新讀全域指標 `data_fd2_chapter_intro_active_metadata_entry_ptr`（0x54137），依序加 list_offset 與 i 得 src，與 src/ 的相加順序相同；零擴展讀 byte 與 0xFF（`ITEM_ID_EMPTY`）比相等，不相等就跳回 0x2D3D5 複製，相等就落到結尾（break），0xFF 本身不複製 |
| 0002d3f8-0002d3fe | src/rsrc/rsrc.c:720-721 | 行為相同 | 回傳 count（ESI 進 EAX），還原 EBP、EDI、ESI、EBX 後 RET，堆疊參數由呼叫者清除；原版中這段結尾也被 fd2_party_roster_class_select_loop、fd2_save_slot_selector_ui、fd2_revive_member_select_loop、fd2_promote_member_select_loop 以 JMP 共用，是編譯器合併相同尾段的結果，不影響本函式的行為 |
