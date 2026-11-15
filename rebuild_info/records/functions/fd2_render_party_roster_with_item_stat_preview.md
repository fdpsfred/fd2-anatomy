# fd2_render_party_roster_with_item_stat_preview

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 `ADD ESP,0x14` 清除）：候選角色的人數，以有號比較截成最多 3 後當要畫的列數。依據：0002ec07, 0002ec0f, 0002ec12, 0002ec21, 0002e992
- 第 2 個堆疊參數（入口 ESP +8）：候選角色索引 byte 陣列的位址，第「`data_fd2_ui_menu_scroll_offset` + 列索引」項是該列的角色索引。依據：0002ec2b-0002ec37
- 第 3 個堆疊參數（入口 ESP +0xC）：預覽道具的道具編號，原樣以第 2 個參數傳給 fd2_compute_equipped_stats_with_item_preview。依據：0002ec3d, 0002ec42
- 第 4 個堆疊參數（入口 ESP +0x10）：要以選取色顯示的名單槽，與 `data_fd2_ui_menu_scroll_offset` + 列索引相等時名稱用 0xC9，否則 0xCD；呼叫者傳選單游標 [0x53C57]。依據：0002ecc6-0002ecd9, 0002e981, 0002ea12
- 第 5 個堆疊參數（入口 ESP +0x14）：目的畫面或工作區（列距 0x140）的基底位址，肖像、名稱、標籤精靈與數字都畫在它加上列欄位移的位置；呼叫者傳工作區 [0x53C63] 或 0xA0000。依據：0002ecb5, 0002ecfd, 0002ed4f, 0002edea, 0002ee39, 0002e97b, 0002ea0d
- 沒有回傳值：結尾 0x2EF87 起只恢復堆疊與暫存器，EAX 是最後一次呼叫留下的值，呼叫者不讀 EAX。依據：0002ef87-0002ef8e, 0002e992, 0002ea23

## 手寫組語函式
- 否：入口是 `PUSH 0x70` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除、以 SHL／ADD 分解的乘法。依據：0002ebe0, 0002ebe5, 0002ec47, 0002ec4a-0002ec51

## 時序敏感
- 否：每次呼叫畫最多 3 列名單後返回，沒有等待或計時迴圈、沒有直接存取埠；呼叫者只在進入選單與游標移動時呼叫一次，不是每個畫格執行。依據：0002ec1c-0002ec25, 0002ef82, 0002e98d, 0002e9bc-0002ea1e

## 計算類函式
- 否：預覽能力值由 fd2_compute_equipped_stats_with_item_preview 算出，本函式只讀取 `runtime_char` 的能力值、比色並畫到畫面。依據：0002ec42, 0002ec5c-0002ec78, 0002ed26

## 痕跡候選
- fd2_display_dialog_scene 的回傳值（結束時的輸出位址）沒有被讀取：0x2ED1C 之後 EAX 在 0x2ED2B 之前就被 fd2_pick_stat_compare_color 的回傳值取代。依據：0002ed17, 0002ed1c, 0002ed26, 0002ed2b

## 只以位址傳出的堆疊實體
- 框架 −0x48 起 0x10 byte（4 個 int32，+0 攻擊力、+4 防禦力、+8 命中、+0xC 閃避的預覽值）的輸出區塊：0x2EC3A `MOV EAX,ESP`（此時 ESP 為入口 −0x48）取得位址，以第 3 個參數傳給 fd2_compute_equipped_stats_with_item_preview 填入，之後在 0x2ED1F、0x2ED9F、0x2EDB7、0x2EE58、0x2EE70、0x2EEE5、0x2EEFD、0x2EF6A 讀回。依據：0002ec3a, 0002ec3c, 0002ec42, 0002ed1f, 0002ed9f, 0002edb7, 0002ee58, 0002ee70, 0002eee5, 0002eefd, 0002ef6a
