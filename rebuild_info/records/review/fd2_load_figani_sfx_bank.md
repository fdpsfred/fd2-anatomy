# fd2_load_figani_sfx_bank

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002bc9a-0002bca6 | src/audio/audio.c:298-299 | 行為相同 | `PUSH 0x20`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存兩個暫存器，`SUB ESP,8` 配置 8 byte 框架（6 byte 陣列對齊到 4）。重建版的探測量同為 0x20，保存的暫存器與框架大小相同 |
| 0002bca9-0002bcad | src/audio/audio.c:298, 302 | 行為相同 | `MOV EAX,[ESP+0x14]` 讀唯一的堆疊參數（ESP 為入口 −0x10，+0x14 即入口 +4），與 `anim_sheet *pose_sheet` 的 cdecl 第 1 個參數相符；`XOR EDX,EDX` 是 `sfx_bank = 0` 的初值，排在陣列複製之前，與 src/ 先宣告 `sfx_bank` 的順序相同 |
| 0002bcaf-0002bcb7 | src/audio/audio.c:303-307 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x525D6`、`MOVSD`、`MOVSW` 把資料區 0x525D6 的 6 byte（30 31 32 33 34 35）複製到框架 [ESP+0]～[ESP+5]，[ESP+6]、[ESP+7] 不寫。src/ 的區域陣列 `fdother_index[6]` 以 `FDOTHER_FIGANI_SFX_BANK_1`～`_6`（0x30～0x35）為初值，重建版同樣以 MOVSD、MOVSW 從自己資料區的初值複製；元素是 uint8，初值逐 byte 相同 |
| 0002bcb9-0002bcc1 | src/audio/audio.c:311 | 行為相同 | `TEST EAX,EAX`／`JZ 0x2BCDD`：指標為 0 時跳到回傳 EDX（0）；`CMP byte ptr [EAX+4],0`／`JZ 0x2BCDD`：`anim_sheet.sfx_bank_id`（+4，uint8）為 0 時同樣回傳 0。src/ 的 `pose_sheet != 0 && pose_sheet->sfx_bank_id` 以短路求值依同樣順序檢查，byte 寬度的真假判斷與原版的 byte 比較相同 |
| 0002bcc3-0002bcd8 | src/audio/audio.c:312-314 | 行為相同 | `MOVZX EAX,byte [EAX+4]` 零擴展 `sfx_bank_id`，`MOVZX EAX,byte [ESP+EAX-1]` 讀 `fdother_index[sfx_bank_id - 1]`，沒有上界檢查（src/ 同樣沒有）；由右至左推入資源編號、0（EDX）、0x51A4D `data_fd2_string_resource_filename_fdother_dat`，呼叫 0x111BA `fd2_load_dat_resource`（cdecl 三個 uint32 參數），`ADD ESP,0xC` 由呼叫端清除。src/ 的三個引數順序與值相同，uint8 元素零擴展成 uint32 |
| 0002bcdb-0002bce4 | src/audio/audio.c:312, 316-317 | 行為相同 | `MOV EDX,EAX` 把載入的指標存入 `sfx_bank`；0x2BCDD `MOV EAX,EDX` 回傳 `sfx_bank`（兩個條件不成立時是 0）；`ADD ESP,8`、`POP EDI`、`POP ESI`、`RET` 釋放框架、還原暫存器並返回，不清除參數，與 cdecl 相符 |
