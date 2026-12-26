# 刪減與未用的素材

[`cut_content/`](../_index.md) 各條目引用的圖與音效，全部由 [`tools/cut_content/media.py`](../../tools/cut_content/media.py) 從原版遊戲檔產生，不手工修改。只放條目引用的項目；文字寫在條目裡，或由條目連到 [`assets/text/`](../../assets/text/_index.md) 的全文。

- 檔名是 `<條目編號>-<遊戲檔>-<編號>`，例如 `c003-dato-0x4a.png`。一張圖收了好幾個編號時省略編號，或在最後加上 `seen`（看得到、供對照的）、`blue` 等字區分。別的條目也可以引用同一個檔。
- 「產生的參數」是 `python tools/media_convert/convert.py` 的參數，意思見 [`tools/media_convert/`](../../tools/media_convert/_index.md)。
- 一組圖合成一張時怎麼排列，見 [`rules.md`](../../tools/media_convert/rules.md#合成一張)。
- 有 `--backdrop` 的圖幾乎全白，所以在沒有畫到的地方填深灰色。其他圖沒有畫到的地方是透明。
- 顏色都用 `FDOTHER.DAT` 第 0x00 筆調色盤。沒有程式會畫的圖（C002、C067），編碼與調色盤是推論，理由見 [`rules.md`](../../tools/media_convert/rules.md)。

新增或改掉一個素材：改下表，執行 `python tools/cut_content/media.py make`，在條目中引用，再執行 `python tools/cut_content/media.py check`。

## 清單

| 檔案 | 產生的參數 | 內容 |
| --- | --- | --- |
| `code/c001a-fdother-0x01-0x00.png` | `FDOTHER.DAT 0x01 0x00` | 戰場上與密碼輸入畫面共用的游標框 |
| `battle_assets/c002-fdother-0x06-0x7d.png` | `FDOTHER.DAT 0x06 0x7D --backdrop 8` | 細長的小光柱 |
| `battle_assets/c004-bg-38.png` | `BG.DAT 38` | 無樹的草原 |
| `battle_assets/c004-tai-38.png` | `TAI.DAT 38` | 草地平台 |
| `battle_assets/c004-bg-45.png` | `BG.DAT 45` | 城門前的木橋 |
| `battle_assets/c004-tai-45.png` | `TAI.DAT 45` | 木板平台 |
| `battle_assets/c004-bg-44.png` | `BG.DAT 44` | 城鎮，供對照 |
| `battle_assets/c004-bg-49.png` | `BG.DAT 49` | 有樹林的草原，供對照 |
| `battle_assets/c012-fdother-0x04-0x0a.png` | `FDOTHER.DAT 0x04 0x0A` | 字母「A」 |
| `battle_assets/c021-fdother-0x04.png` | `FDOTHER.DAT 0x04 0x0A-0x10,0x12-0x15,0x17-0x18,0x1A-0x23,0x112,0x113,0x67E,0x67F,0x680,0x328,0x32A,0x3AE,0x681 --columns 23` | 玩家看不到的 32 個字 |
| `battle_assets/c042-fdother-0x1e.png` | `FDOTHER.DAT 0x1E 0x00-0x1F --columns 4 --backdrop 8` | 敵方施放聖光彈，32 格 |
| `battle_assets/c042-fdother-0x1c.png` | `FDOTHER.DAT 0x1C 0x00-0x1F --columns 4 --backdrop 8` | 我方施放聖光彈，32 格，供對照 |
| `battle_assets/c042-fdother-0x59-0.wav` | `FDOTHER.DAT 0x59 0` | 聖光彈施法者出手的音效 |
| `battle_assets/c042-fdother-0x59-1.wav` | `FDOTHER.DAT 0x59 1` | 聖光彈的光束飛出的音效 |
| `battle_assets/c042-fdother-0x59-2.wav` | `FDOTHER.DAT 0x59 2` | 聖光彈爆開的音效 |
| `battle_assets/c047-figani-337.png` | `FIGANI.DAT 337 18,19 --columns 1` | 播出的最後一格與沒有播出的一格 |
| `battle_assets/c047-figani-336-0.png` | `FIGANI.DAT 336 0` | 待機，供對照 |
| `battle_assets/c067-fdother-0x05.png` | `FDOTHER.DAT 0x05 0x37-0x3D` | 彎起的手臂（第 4 個）與前後各三個圖示 |
| `battle_assets/c069-figani-340.png` | `FIGANI.DAT 340 0-15 --columns 4` | 光束砲座的發射動畫，16 格 |
| `battle_assets/c069-figani-339-0.png` | `FIGANI.DAT 339 0` | 待機，供對照 |
| `battle_assets/c070-fdother-0x25.png` | `FDOTHER.DAT 0x25 0-4 --backdrop 8` | 我方施放的落雷，5 格 |
| `battle_assets/c070-fdother-0x26.png` | `FDOTHER.DAT 0x26 0-4 --backdrop 8` | 敵方施放的落雷，5 格 |
| `battle_assets/c072-fdother-0x33-3.wav` | `FDOTHER.DAT 0x33 3` | 沒有播放的短響 |
| `battle_assets/c087a-fdother-0x36.png` | `FDOTHER.DAT 0x36 0x09-0x0C,0x6C,0x6D --columns 2 --over 0x00` | 天空上的大陸，6 格 |
| `battle_assets/c095-fdother-0x02.png` | `FDOTHER.DAT 0x02 0x0C,0x0F,0x12,0x15,0x18,0x1E,0x21,0x0E,0x11,0x14,0x17,0x1A,0x20,0x23 --columns 7` | 七個選項平常的圖（上）與紅底的圖（下） |
| `battle_assets/c095-fdother-0x02-seen.png` | `FDOTHER.DAT 0x02 0x00,0x1B,0x02,0x1D --columns 2` | 攻擊與給予平常的圖（上）與紅底的圖（下），供對照 |
| `units/c003-dato-0x4a.png` | `DATO.DAT 0x4A 0-3` | 沒有出場的惡魔的頭像，四個表情 |
| `units/c003-fdicon-0x4a.png` | `FDICON.B24 0x4A 0-2` | 紫帽紫袍的人，三格 |
| `units/c003-dato-0x6d-0.png` | `DATO.DAT 0x6D 0` | 會出場的惡魔的頭像，供對照 |
| `units/c003-fdicon-0x6d-0.png` | `FDICON.B24 0x6D 0` | 會出場的惡魔的地圖小圖，供對照 |
| `units/c013-dato-0x30-0.png` | `DATO.DAT 0x30 0` | 序章的國王的頭像 |
| `units/c013-fdicon-0x30.png` | `FDICON.B24 0x30 0-2` | 序章的國王，三格 |
| `units/c013-fdicon-0x10-0.png` | `FDICON.B24 0x10 0` | 凱拉斯原本的地圖小圖，供對照 |
| `units/c013-figani-48-0.png` | `FIGANI.DAT 48 0` | 凱拉斯原本的戰鬥圖，供對照 |
| `units/c032-dato.png` | `DATO.DAT 0x80-0x84 0` | 五位店員的頭像，供對照 |
| `units/c050-fdicon-0x43.png` | `FDICON.B24 0x43 0-2` | 藍髮綠披肩的人物，三格 |
| `units/c050-fdicon-seen.png` | `FDICON.B24 0x30,0x42,0x11 0` | 國王、皇后、米亞斯多德，供對照 |
| `units/c059-dato.png` | `DATO.DAT 0x42,0x43 0` | 第二種轉職的頭像：凱拉斯的是皇后，米亞斯多德的與原本相同 |
| `units/c059-fdicon-0x42.png` | `FDICON.B24 0x42 0-2` | 序章的皇后，三格 |
| `units/c059-fdicon-seen.png` | `FDICON.B24 0x10,0x11 0` | 凱拉斯、米亞斯多德原本的地圖小圖，供對照 |
| `units/c090-figani-117-0.png` | `FIGANI.DAT 117 0` | 聖騎士形態的待機圖 |
| `units/c090-figani-118.png` | `FIGANI.DAT 118 0-16 --columns 4` | 聖騎士形態的攻擊圖，17 格 |
| `units/c090-figani-21.png` | `FIGANI.DAT 21 0-3` | 原本的待機圖，4 格，供對照 |
| `units/c090-figani-22.png` | `FIGANI.DAT 22 0-16 --columns 4` | 原本的攻擊圖，17 格，供對照 |
| `units/c090-fdicon-0x07-0.png` | `FDICON.B24 0x07 0` | 原本的地圖小圖，供對照 |
| `units/c090-dato.png` | `DATO.DAT 0x27,0x39 0` | 兩個形態的頭像：老人、只有底色 |
| `units/c097-dato.png` | `DATO.DAT 0x69,0x7F 0-3 --columns 4` | 雷龍（上）與暗黑龍（下）的頭像，全是底色 |
| `units/c097-dato-0x68.png` | `DATO.DAT 0x68 0-3` | 火龍的頭像，四個表情，供對照 |
| `story/c024a-fdshap-0x08.png` | `FDSHAP.DAT 0x08 0x18-0x2F,0x49 --columns 4` | 亮綠色草地 |
| `story/c024a-fdshap-0x0c-blue.png` | `FDSHAP.DAT 0x0C 0xC0,0xC2,0xC4,0xC6,0xC8,0xCA,0xCC-0xCE --columns 3` | 藍白帳篷 |
| `story/c024a-fdshap-0x0c-grey.png` | `FDSHAP.DAT 0x0C 0xD0,0xD2,0xD4,0xD6,0xD8,0xDA,0xDC-0xDE --columns 3` | 灰綠帳篷 |
| `story/c024a-fdshap-0x0c-chest.png` | `FDSHAP.DAT 0x0C 0x90-0x97,0x105-0x108 --columns 4` | 緊貼帳篷的寶箱，關著與打開的 |
| `story/c024a-fdshap-0x11.png` | `FDSHAP.DAT 0x11 0x122-0x130 --columns 3` | 上下走向的吊橋 |
| `story/c024a-fdshap-0x14.png` | `FDSHAP.DAT 0x14 0x10-0x1F --columns 4` | 黃土地板房間的牆角 |
| `story/c024a-fdshap-0x16.png` | `FDSHAP.DAT 0x16 0x135,0x137 --columns 1` | 岩地上的圓球石像 |
| `story/c024a-fdshap-0x1d-wall.png` | `FDSHAP.DAT 0x1D 0x18-0x1F --columns 8` | 嵌著面板與鐵門的管線牆 |
| `story/c024a-fdshap-0x1d-pieces.png` | `FDSHAP.DAT 0x1D 0x20-0x2F --columns 4` | 管線牆與藍色平面的零散邊角 |
| `story/c024a-fdshap-0x1d-yellow.png` | `FDSHAP.DAT 0x1D 0x30-0x3F --columns 4` | 牆外亮黃色的牆角 |
| `story/c024a-fdshap-0x20.png` | `FDSHAP.DAT 0x20 0x84-0x89 --columns 2` | 沒有欄杆的紅地毯階梯 |
| `story/c035-fdicon.png` | `FDICON.B24 0x12,0x13,0x07,0x06,0x11,0x5B,0x7C,0x75,0x7A,0x78,0x73,0x6C,0x50,0x71,0x56,0x44 0 --columns 5` | 名單上的單位：五名夥伴（第 1 列）、十種敵人（第 2、3 列）、士兵（第 4 列），供對照 |
| `story/c060-fdother-0x04.png` | `FDOTHER.DAT 0x04 0x00-0x23 --columns 18` | 字型的 0～9 與 A～Z |
| `story/c073-fdicon.png` | `FDICON.B24 0x67,0x4C 0` | 獸人隊長、士兵，供對照 |
| `story/c074-fdshap-0x09.png` | `FDSHAP.DAT 0x09 0x60-0x6F --columns 4` | 大火球 |
| `story/c075-fdicon-0x66-0.png` | `FDICON.B24 0x66 0` | 獸人，供對照 |
| `story/c081-dato-0x74-0.png` | `DATO.DAT 0x74 0` | 機甲隊長的頭像，供對照 |
| `story/c082a-fdicon-0x52-0.png` | `FDICON.B24 0x52 0` | 騎兵，供對照 |
| `story/c089-fdshap-0x00.png` | `FDSHAP.DAT 0x00 0xC0-0xC8 --columns 3` | 草地版的魔法陣 |
| `story/c089-fdshap-0x02.png` | `FDSHAP.DAT 0x02 0xA4-0xAC --columns 3` | 岩地版的魔法陣 |
| `story/c089-fdshap-0x15.png` | `FDSHAP.DAT 0x15 0x5C-0x61 --columns 3` | 石板地版的魔法陣，供對照 |
