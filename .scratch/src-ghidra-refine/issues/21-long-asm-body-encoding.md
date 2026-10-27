# 長手寫組語本體的寫法

Type: grilling
Status: open
Blocked by: 20

## Question

[手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 證明整個本體寫成 `#pragma aux` 可以對齊原版，但 wcc386 9.5a 的單一 aux 區段最多 127 bytes（超過可能被靜默截斷）、標籤只在區段內有效、往前的條件跳躍一律編成短跳，所以長本體要拆成多段，跨段與遠距離的跳躍要用 `db` 寫出原版位移（試做裡 `fd2_rle_blit_sprite` 拆 6 段、15 個這種跳躍）；同一原始檔裡逐 byte 相同的尾段還會被編譯器合併。這讓組語版難讀、易錯，正確性完全靠逐條指令比對關卡。要決定：

- 長本體的寫法：維持「aux 分段 + `db` 跳躍」並規定拆段位置、跳躍的寫法與註解格式；或改用 9.5a 以外的組譯器（產生 OMF 物件給 wlink 連結）寫獨立的 `.asm`，評估是否違反「以 Watcom 9.5a 建置」的前提與建置流程的影響；或由腳本從原版 bytes 產生 aux（與「語意判斷不交給機械」及可讀性的關係）；或其他做法。是否需要修訂 `docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`。
- 尾段合併的處理：獨立原始檔、檔內排列，或其他避開方式；判斷者如何事先知道哪些函式會被合併（逐條比對是事後偵測）。
- 逐條指令比對（`proto_asmalign_insncmp.java`／`.py`）列為組語版建置關卡的具體形式：比對對象、何時跑、與 `rebuild_info/verification.md` 關卡的關係（可與 [三層驗證的最終規格](09-verification-spec.md) 一起定）。
