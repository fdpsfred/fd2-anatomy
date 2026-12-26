# cut_content/media/_index.md

判斷者：agent
commit：637bbae4a

## L3-11 7:7a1359eb3680

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 素材都由工具從原版遊戲檔產生，只放條目引用的項目；文字在條目裡或在 assets/text/ | repo tools/cut_content/media.py；run `python tools/cut_content/media.py check`，69 個素材、0 個問題；repo assets/text/_index.md | 保留 | |
| 檔名的寫法；別的條目也可以引用 | repo tools/cut_content/media.py；repo cut_content/units.md | 保留 | |
| 產生的參數是 convert.py 的參數；合成一張的排法、間隔與相對位置 | repo tools/media_convert/convert.py；repo tools/media_convert/pictures.py；repo tools/media_convert/rules.md | 保留 | |
| 有 `--backdrop` 的圖幾乎全白，其他圖沒有畫到的地方透明 | run `python tools/cut_content/media.py make`，逐張看過；repo tools/media_convert/pictures.py | 保留 | |
| 顏色都用第 0x00 條調色盤；C002、C067 的編碼與調色盤是推論 | repo tools/media_convert/rules.md | 保留 | |
| 新增或改掉一個素材的步驟 | repo tools/cut_content/media.py；repo tools/cut_content/_index.md | 保留 | |

## L15-85 71:eb264143e139

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `code/c001a-fdother-0x01-0x00.png` 的產生參數與內容：戰場上與密碼輸入畫面共用的游標框 | run `python tools/cut_content/media.py make code/c001a-fdother-0x01-0x00.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c002-fdother-0x06-0x7d.png` 的產生參數與內容：細長的小光柱 | run `python tools/cut_content/media.py make battle_assets/c002-fdother-0x06-0x7d.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-bg-38.png` 的產生參數與內容：無樹的草原 | run `python tools/cut_content/media.py make battle_assets/c004-bg-38.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-tai-38.png` 的產生參數與內容：草地平台 | run `python tools/cut_content/media.py make battle_assets/c004-tai-38.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-bg-45.png` 的產生參數與內容：城門前的木橋 | run `python tools/cut_content/media.py make battle_assets/c004-bg-45.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-tai-45.png` 的產生參數與內容：木板平台 | run `python tools/cut_content/media.py make battle_assets/c004-tai-45.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-bg-44.png` 的產生參數與內容：城鎮，供對照 | run `python tools/cut_content/media.py make battle_assets/c004-bg-44.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c004-bg-49.png` 的產生參數與內容：有樹林的草原，供對照 | run `python tools/cut_content/media.py make battle_assets/c004-bg-49.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c012-fdother-0x04-0x0a.png` 的產生參數與內容：字母「A」 | run `python tools/cut_content/media.py make battle_assets/c012-fdother-0x04-0x0a.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c021-fdother-0x04.png` 的產生參數與內容：玩家看不到的 32 個字 | run `python tools/cut_content/media.py make battle_assets/c021-fdother-0x04.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c042-fdother-0x1e.png` 的產生參數與內容：敵方施放聖光彈，32 格 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x1e.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c042-fdother-0x1c.png` 的產生參數與內容：我方施放聖光彈，32 格，供對照 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x1c.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c042-fdother-0x59-0.wav` 的產生參數與內容：聖光彈施法者出手的音效 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x59-0.wav`，以 python 的 wave 讀出長度與取樣率 | 保留 | |
| `battle_assets/c042-fdother-0x59-1.wav` 的產生參數與內容：聖光彈的光束飛出的音效 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x59-1.wav`，以 python 的 wave 讀出長度與取樣率 | 保留 | |
| `battle_assets/c042-fdother-0x59-2.wav` 的產生參數與內容：聖光彈爆開的音效 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x59-2.wav`，以 python 的 wave 讀出長度與取樣率 | 保留 | |
| `battle_assets/c047-figani-337.png` 的產生參數與內容：播出的最後一格與沒有播出的一格 | run `python tools/cut_content/media.py make battle_assets/c047-figani-337.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c047-figani-336-0.png` 的產生參數與內容：待機，供對照 | run `python tools/cut_content/media.py make battle_assets/c047-figani-336-0.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c067-fdother-0x05.png` 的產生參數與內容：彎起的手臂（第 4 個）與前後各三個圖示 | run `python tools/cut_content/media.py make battle_assets/c067-fdother-0x05.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c069-figani-340.png` 的產生參數與內容：光束砲座的發射動畫，16 格 | run `python tools/cut_content/media.py make battle_assets/c069-figani-340.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c069-figani-339-0.png` 的產生參數與內容：待機，供對照 | run `python tools/cut_content/media.py make battle_assets/c069-figani-339-0.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c070-fdother-0x25.png` 的產生參數與內容：我方施放的落雷，5 格 | run `python tools/cut_content/media.py make battle_assets/c070-fdother-0x25.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c070-fdother-0x26.png` 的產生參數與內容：敵方施放的落雷，5 格 | run `python tools/cut_content/media.py make battle_assets/c070-fdother-0x26.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c072-fdother-0x33-3.wav` 的產生參數與內容：沒有播放的短響 | run `python tools/cut_content/media.py make battle_assets/c072-fdother-0x33-3.wav`，以 python 的 wave 讀出長度與取樣率 | 保留 | |
| `battle_assets/c087a-fdother-0x36.png` 的產生參數與內容：天空上的大陸，6 格 | run `python tools/cut_content/media.py make battle_assets/c087a-fdother-0x36.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c095-fdother-0x02.png` 的產生參數與內容：七個選項平常的圖（上）與紅底的圖（下） | run `python tools/cut_content/media.py make battle_assets/c095-fdother-0x02.png`，看圖，內容相符 | 保留 | |
| `battle_assets/c095-fdother-0x02-seen.png` 的產生參數與內容：攻擊與給予平常的圖（上）與紅底的圖（下），供對照 | run `python tools/cut_content/media.py make battle_assets/c095-fdother-0x02-seen.png`，看圖，內容相符 | 保留 | |
| `units/c003-dato-0x4a.png` 的產生參數與內容：沒有出場的惡魔的頭像，四個表情 | run `python tools/cut_content/media.py make units/c003-dato-0x4a.png`，看圖，內容相符 | 保留 | |
| `units/c003-fdicon-0x4a.png` 的產生參數與內容：紫帽紫袍的人，三格 | run `python tools/cut_content/media.py make units/c003-fdicon-0x4a.png`，看圖，內容相符 | 保留 | |
| `units/c003-dato-0x6d-0.png` 的產生參數與內容：會出場的惡魔的頭像，供對照 | run `python tools/cut_content/media.py make units/c003-dato-0x6d-0.png`，看圖，內容相符 | 保留 | |
| `units/c003-fdicon-0x6d-0.png` 的產生參數與內容：會出場的惡魔的地圖小圖，供對照 | run `python tools/cut_content/media.py make units/c003-fdicon-0x6d-0.png`，看圖，內容相符 | 保留 | |
| `units/c013-dato-0x30-0.png` 的產生參數與內容：序章的國王的頭像 | run `python tools/cut_content/media.py make units/c013-dato-0x30-0.png`，看圖，內容相符 | 保留 | |
| `units/c013-fdicon-0x30.png` 的產生參數與內容：序章的國王，三格 | run `python tools/cut_content/media.py make units/c013-fdicon-0x30.png`，看圖，內容相符 | 保留 | |
| `units/c013-fdicon-0x10-0.png` 的產生參數與內容：凱拉斯原本的地圖小圖，供對照 | run `python tools/cut_content/media.py make units/c013-fdicon-0x10-0.png`，看圖，內容相符 | 保留 | |
| `units/c013-figani-48-0.png` 的產生參數與內容：凱拉斯原本的戰鬥圖，供對照 | run `python tools/cut_content/media.py make units/c013-figani-48-0.png`，看圖，內容相符 | 保留 | |
| `units/c032-dato.png` 的產生參數與內容：五位店員的頭像，供對照 | run `python tools/cut_content/media.py make units/c032-dato.png`，看圖，內容相符 | 保留 | |
| `units/c050-fdicon-0x43.png` 的產生參數與內容：藍髮綠披肩的人物，三格 | run `python tools/cut_content/media.py make units/c050-fdicon-0x43.png`，看圖，內容相符 | 保留 | |
| `units/c050-fdicon-seen.png` 的產生參數與內容：國王、皇后、米亞斯多德，供對照 | run `python tools/cut_content/media.py make units/c050-fdicon-seen.png`，看圖，內容相符 | 保留 | |
| `units/c059-dato.png` 的產生參數與內容：第二種轉職的頭像：凱拉斯的是皇后，米亞斯多德的與原本相同 | run `python tools/cut_content/media.py make units/c059-dato.png`，看圖，內容相符 | 保留 | |
| `units/c059-fdicon-0x42.png` 的產生參數與內容：序章的皇后，三格 | run `python tools/cut_content/media.py make units/c059-fdicon-0x42.png`，看圖，內容相符 | 保留 | |
| `units/c059-fdicon-seen.png` 的產生參數與內容：凱拉斯、米亞斯多德原本的地圖小圖，供對照 | run `python tools/cut_content/media.py make units/c059-fdicon-seen.png`，看圖，內容相符 | 保留 | |
| `units/c090-figani-117-0.png` 的產生參數與內容：聖騎士形態的待機圖 | run `python tools/cut_content/media.py make units/c090-figani-117-0.png`，看圖，內容相符 | 保留 | |
| `units/c090-figani-118.png` 的產生參數與內容：聖騎士形態的攻擊圖，17 格 | run `python tools/cut_content/media.py make units/c090-figani-118.png`，看圖，內容相符 | 保留 | |
| `units/c090-figani-21.png` 的產生參數與內容：原本的待機圖，4 格，供對照 | run `python tools/cut_content/media.py make units/c090-figani-21.png`，看圖，內容相符 | 保留 | |
| `units/c090-figani-22.png` 的產生參數與內容：原本的攻擊圖，17 格，供對照 | run `python tools/cut_content/media.py make units/c090-figani-22.png`，看圖，內容相符 | 保留 | |
| `units/c090-fdicon-0x07-0.png` 的產生參數與內容：原本的地圖小圖，供對照 | run `python tools/cut_content/media.py make units/c090-fdicon-0x07-0.png`，看圖，內容相符 | 保留 | |
| `units/c090-dato.png` 的產生參數與內容：兩個形態的頭像：老人、只有底色 | run `python tools/cut_content/media.py make units/c090-dato.png`，看圖，內容相符 | 保留 | |
| `units/c097-dato.png` 的產生參數與內容：雷龍（上）與暗黑龍（下）的頭像，全是底色 | run `python tools/cut_content/media.py make units/c097-dato.png`，看圖，內容相符 | 保留 | |
| `units/c097-dato-0x68.png` 的產生參數與內容：火龍的頭像，四個表情，供對照 | run `python tools/cut_content/media.py make units/c097-dato-0x68.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x08.png` 的產生參數與內容：亮綠色草地 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x08.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x0c-blue.png` 的產生參數與內容：藍白帳篷 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x0c-blue.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x0c-grey.png` 的產生參數與內容：灰綠帳篷 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x0c-grey.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x0c-chest.png` 的產生參數與內容：緊貼帳篷的寶箱，關著與打開的 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x0c-chest.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x11.png` 的產生參數與內容：上下走向的吊橋 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x11.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x14.png` 的產生參數與內容：黃土地板房間的牆角 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x14.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x16.png` 的產生參數與內容：岩地上的圓球石像 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x16.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x1d-wall.png` 的產生參數與內容：嵌著面板與鐵門的管線牆 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x1d-wall.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x1d-pieces.png` 的產生參數與內容：管線牆與藍色平面的零散邊角 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x1d-pieces.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x1d-yellow.png` 的產生參數與內容：牆外亮黃色的牆角 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x1d-yellow.png`，看圖，內容相符 | 保留 | |
| `story/c024a-fdshap-0x20.png` 的產生參數與內容：沒有欄杆的紅地毯階梯 | run `python tools/cut_content/media.py make story/c024a-fdshap-0x20.png`，看圖，內容相符 | 保留 | |
| `story/c035-fdicon.png` 的產生參數與內容：名單上的單位：五名夥伴（第 1 列）、十種敵人（第 2、3 列）、士兵（第 4 列），供對照 | run `python tools/cut_content/media.py make story/c035-fdicon.png`，看圖，內容相符 | 保留 | |
| `story/c060-fdother-0x04.png` 的產生參數與內容：字型的 0～9 與 A～Z | run `python tools/cut_content/media.py make story/c060-fdother-0x04.png`，看圖，內容相符 | 保留 | |
| `story/c073-fdicon.png` 的產生參數與內容：獸人隊長、士兵，供對照 | run `python tools/cut_content/media.py make story/c073-fdicon.png`，看圖，內容相符 | 保留 | |
| `story/c074-fdshap-0x09.png` 的產生參數與內容：大火球 | run `python tools/cut_content/media.py make story/c074-fdshap-0x09.png`，看圖，內容相符 | 保留 | |
| `story/c075-fdicon-0x66-0.png` 的產生參數與內容：獸人，供對照 | run `python tools/cut_content/media.py make story/c075-fdicon-0x66-0.png`，看圖，內容相符 | 保留 | |
| `story/c081-dato-0x74-0.png` 的產生參數與內容：機甲隊長的頭像，供對照 | run `python tools/cut_content/media.py make story/c081-dato-0x74-0.png`，看圖，內容相符 | 保留 | |
| `story/c082a-fdicon-0x52-0.png` 的產生參數與內容：騎兵，供對照 | run `python tools/cut_content/media.py make story/c082a-fdicon-0x52-0.png`，看圖，內容相符 | 保留 | |
| `story/c089-fdshap-0x00.png` 的產生參數與內容：草地版的魔法陣 | run `python tools/cut_content/media.py make story/c089-fdshap-0x00.png`，看圖，內容相符 | 保留 | |
| `story/c089-fdshap-0x02.png` 的產生參數與內容：岩地版的魔法陣 | run `python tools/cut_content/media.py make story/c089-fdshap-0x02.png`，看圖，內容相符 | 保留 | |
| `story/c089-fdshap-0x15.png` 的產生參數與內容：石板地版的魔法陣，供對照 | run `python tools/cut_content/media.py make story/c089-fdshap-0x15.png`，看圖，內容相符 | 保留 | |
