# fd2_chapter_transition_menu

判斷者：agent

## 參數
- 無傳入參數：函式不讀入口 ESP 以上的堆疊槽，所有堆疊讀寫都落在 `SUB ESP,0x10` 配置的框架內（−0x1C～−0x10）；進入時保存 EBX、ESI、EDI 後都先重新賦值（EDI 0x2CAF3、ESI 0x2CAF7、EBX 0x2CBBD），EAX、ECX、EDX 進入後沒有被讀取。依據：0002cae1-0002cae4, 0002caf3, 0002caf7, 0002cbbd
- 回傳值 EAX：0 或 1，當布林使用。存檔詢問分支在招募畫面完成後、開場選單分支在確認時游標為選項 2（出口）時回傳 0（0x2CCFD XOR EAX,EAX）；開場選單以其他選項確認時回傳 1；兩個呼叫者為 0 時以 `data_fd2_chapter_current_chapter_id` 查 0x51D71 的表呼叫章節初始化。依據：0002ccfd, 0002ccff, 0002cf58, 0002cf5f, 0002cf65, 00025e2a-00025e3a, 000260e5-000260f5

## 手寫組語函式
- 否：入口是 `PUSH 0x44` 加 `CALL __CHK` 的編譯器序言，保存 EBX、ESI、EDI 並 `SUB ESP,0x10`，其餘是 cdecl 呼叫與 `ADD ESP` 清除、區域陣列初始化的 MOVSW／MOVSB，結尾 `ADD ESP,0x10`、POP 三個暫存器、RET。依據：0002cad7, 0002cadc, 0002cae4, 0002cafc, 0002cafe, 0002cf6a-0002cf70

## 時序敏感
- 否：開場選單的動畫節奏由 BIOS 計時 0x46C 的差值（≥4 tick 或為負）決定，輪詢迴圈的指令數不影響推進速度；其餘是依序呼叫對話、存檔、招募與繪製函式。依據：0002cdbe-0002ce10

## 計算類函式
- 否：只釋放與重建章節資源、播放對話與選單、處理按鍵改變游標，唯一的運算是名單元素位移（×0x50）與 tick 差值，不計算遊戲數值。依據：0002cbc8-0002cbd2, 0002cddd, 0002ce2d-0002cef7

## 痕跡候選
- 掃描碼 0x22（G 鍵）在開場選單中輪替播放 FDMUS.DAT 樂曲 0～9，沒有畫面提示，是除錯用的功能。依據：0002ce4d, 0002ce52-0002ce6d
- 釋放 `data_fd2_portrait_sprite_cache` 後沒有把它清為 0（前四個指標都在釋放後清 0）。依據：0002cb88-0002cb9c
- `data_fd2_chapter_intro_menu_overlay_buf_ptr` 在 0x2CD8A 寫 0 後，沒有被讀取就在 0x2CDA5 被 fd2_load_dat_resource 的結果覆寫。依據：0002cd8a, 0002cda5
- 框架 −0x1C 的 dword 只在 0x2CAEC 寫入 0，唯一的讀取是 0x2CD4F 當 fd2_load_dat_resource 的舊緩衝區參數，值永遠是 0。依據：0002caec, 0002cd4f
- 0x2CDDF `MOV EAX,EDX` 把 tick 差值複製到 EAX，之後沒有指令讀這個 EAX（兩個判斷都用 EDX，接下來的 0x2CDC6 或 0x2CE03 呼叫會覆寫 EAX）：差值另存進一個區域變數的寫法留下的複製。依據：0002cddd-0002cde8, 0002cdc6, 0002ce03
- 存檔畫面用的圖集 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 在 0x2CCC4 釋放後沒有清為 0（fd2_main_menu_dispatcher 在 0x260C7 釋放同一個全域後有 0x260CF 清 0）；本函式 0x2CC9C 與其他函式把它的舊值當 fd2_load_dat_resource 的「先釋放的舊緩衝區」傳入，留下的舊指標會不會被再釋放一次是推論，沒有逐一讀過之後的路徑。依據：0002cc9c, 0002ccbe-0002ccc9, 000260c1-000260cf
- 名單指標 0x53BF7 在 0x2CBC2 讀進 ECX（在 `PUSH ESI` 之後、索引乘 0x50 之前），WPP386 對「全域指標直接加索引」的寫法不會這樣排（先算索引再加全域）；重建版要把指標先存進具名區域變數才得到同樣的指令，推論原始碼經由內嵌函式或巨集取名單元素。依據：0002cbc1-0002cbd2

## 只以位址傳出的堆疊實體
- 無：唯一的堆疊位址複製是 0x2CAF3 `LEA EDI,[ESP+0x4]`，只當 MOVSW／MOVSB 複製 0x526D7 三 byte 表到框架 −0x18 的目的位址，沒有傳給任何 callee；之後以 [ESP+EAX+4] 直接索引讀取。依據：0002caf3, 0002cafc, 0002cafe, 0002cd49
