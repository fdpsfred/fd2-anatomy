# fd2_load_figani_sfx_bank

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫，呼叫者以 ADD ESP,0x4 清除）：FIGANI 動畫資料緩衝區指標，可為 0；只讀它 +4 的 uint8 音效庫編號（1 起算，0 表示沒有音效庫）。依據：0002bca9, 0002bcb9, 0002bcbd, 0002bcc3, 00027a29
- 回傳值 EAX：fd2_load_dat_resource 以 FDOTHER.DAT（0x51A4D）、舊緩衝區 0、資源編號 對照表[編號−1] 讀出的音效庫堆積緩衝區指標；參數為 0 或編號為 0 時回傳 0。依據：0002bcad, 0002bccc-0002bcd3, 0002bcdb, 0002bcdd

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，6 byte 對照表以內嵌 memcpy 的 MOVSD、MOVSW 複製到區域陣列，其餘是 cdecl 呼叫與 `ADD ESP` 清除。依據：0002bc9a-0002bc9f, 0002bcb6, 0002bcb7, 0002bcd8

## 時序敏感
- 否：每次動畫只呼叫一次，以檔案 I/O 載入音效庫，沒有迴圈或硬體存取。依據：0002bc9a-0002bce4

## 計算類函式
- 否：唯一的運算是以音效庫編號減 1 查 6 項對照表得到 FDOTHER.DAT 資源編號，不計算遊戲數值。依據：0002bcc3, 0002bcc7

## 痕跡候選
- 區域陣列配置 8 byte 只寫入前 6 byte，索引沒有上界檢查：音效庫編號 7、8 會讀到未寫入的陣列 +6、+7，大於 8 會讀到陣列以外的堆疊。依據：0002bca6, 0002bcb6, 0002bcb7, 0002bcc7

## 只以位址傳出的堆疊實體
- 無：0x2BCAF `MOV EDI,ESP` 複製的框架 −0x10 位址只當作 MOVSD、MOVSW 的目的地，區域陣列以 ESP 直接索引讀取，沒有把堆疊位址傳給 callee。依據：0002bcaf, 0002bcb6, 0002bcc7
