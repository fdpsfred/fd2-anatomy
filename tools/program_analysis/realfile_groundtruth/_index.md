# tools/program_analysis/realfile_groundtruth/

`dump_real.py` 直接讀真實遊戲檔，以 JSON 印出部分資源的位置與大小，以及 `FD2.SAV` 解密後的欄位，供核對期望值時使用。沒有參數。
要列出或解碼其他資源，用 [`tools/decoders/`](../../decoders/_index.md)。
