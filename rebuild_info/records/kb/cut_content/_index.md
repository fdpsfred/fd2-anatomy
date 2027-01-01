# cut_content/_index.md

判斷者：agent
commit：84e714f53

## L3-5 2:93dc63c5029d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部條目都以執行檔、src/ 或遊戲檔驗證過，寫出是什麼、為什麼與暗示 | repo rebuild_info/records/_index.md；run `python tools/cut_content/entries.py check`，103 條、0 個問題 | 保留 | |
| 本檔擁有判定規則、總表與排除清單，條目在五個主題檔 | repo cut_content/_index.md；repo cut_content/code.md；repo cut_content/battle_assets.md；repo cut_content/units.md；repo cut_content/items.md；repo cut_content/story.md | 保留 | |

## L9-15 7:5aa41f6e3dc4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式功能的範圍 | repo cut_content/code.md | 保留 | |
| 戰鬥與畫面素材的範圍 | repo cut_content/battle_assets.md | 保留 | |
| 角色、敵人、職業與法術的範圍 | repo cut_content/units.md | 保留 | |
| 道具的範圍，包括取得道具的途徑 | repo cut_content/items.md | 保留 | |
| 劇情、章節與地圖的範圍 | repo cut_content/story.md | 保留 | |

## L19-25 6:851844a34eab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 詞彙定義在 GLOSSARY.md | repo GLOSSARY.md:111-129 | 保留 | |
| 殘留內容缺的是路徑 | repo GLOSSARY.md:111-129 | 保留 | |
| 空殼缺的是內容 | repo GLOSSARY.md:111-129 | 保留 | |
| 被封住的內容：內容與路徑都在，被原版 bug 擋住；成因寫在 known_bugs.md | repo GLOSSARY.md:111-129；repo program_info/known_bugs.md | 保留 | |

## L27-30 3:ac2f5f70a4d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 否定性結論的意思；例子「33 張地圖都會載入」 | repo GLOSSARY.md:111-129；repo cut_content/story.md | 保留 | |
| 排除包括編譯器產物、第三方程式庫、防禦性分支、沒有影響內容的資料填錯，以及有在使用的東西 | repo GLOSSARY.md:111-129；repo rebuild_info/records/cut_content/C091.md；repo rebuild_info/records/cut_content/C020.md | 保留 | |

## L32-44 11:e443b40ebec5

commit：f2132b79c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有程式讀的欄位：值不同是殘留內容、全部是預設值或從來沒有寫入是空殼、複本、保留位元組或紀錄尾端的容量排除 | repo rebuild_info/records/cut_content/C015.md；repo rebuild_info/records/cut_content/C016.md；repo rebuild_info/records/cut_content/C088.md；repo rebuild_info/records/cut_content/C104.md；repo rebuild_info/records/cut_content/C033.md；repo rebuild_info/records/cut_content/C014.md；repo rebuild_info/records/cut_content/C009.md | 保留 | |
| 沒有呼叫者的函式：做的事別處沒有是殘留內容，與使用中的相同就排除 | repo rebuild_info/records/cut_content/C053.md；repo rebuild_info/records/cut_content/C054.md；repo rebuild_info/records/cut_content/C052.md | 保留 | |
| 走不到的分支與沒有人用的參數值：程式完整是殘留內容，只擋不合理的輸入就排除 | repo rebuild_info/records/cut_content/C022.md；repo rebuild_info/records/cut_content/C061.md；repo rebuild_info/records/cut_content/C085.md；repo rebuild_info/records/cut_content/C010.md | 保留 | |
| 被一個資料值關掉的內容：分不出刻意或填錯是殘留內容，看得出錯了是被封住的內容 | repo rebuild_info/records/cut_content/C047.md；repo rebuild_info/records/cut_content/C075.md；repo rebuild_info/records/cut_content/C076.md；repo rebuild_info/records/cut_content/C077.md | 保留 | |
| 空的編號：夾在使用中的編號之間、別的表也有一列，或程式替它各寫了一個空的函式是空殼；只是沒有填滿就排除 | repo rebuild_info/records/cut_content/C005.md；repo rebuild_info/records/cut_content/C026.md；repo rebuild_info/records/cut_content/C058.md；repo rebuild_info/records/cut_content/C103.md；repo rebuild_info/records/cut_content/C057.md；repo rebuild_info/records/cut_content/C030.md；repo rebuild_info/records/cut_content/C071.md | 修改 | 補上空的函式這一種情形，C057 的五個事件排在表尾，原本的寫法涵蓋不到 |
| 圖集多出來的圖：別處看不到是殘留內容，看得到就排除 | repo rebuild_info/records/cut_content/C024.md；repo rebuild_info/records/cut_content/C067.md；repo rebuild_info/records/cut_content/C031.md | 保留 | |
| 只有敵人或友軍使用而看得到的排除，只收替玩家另外做好的部分 | repo rebuild_info/records/cut_content/C019.md；repo rebuild_info/records/cut_content/C020.md | 保留 | |
| 沒有第一代的資料可以對照，看起來像的照規則歸類並寫判斷不出來 | repo GLOSSARY.md:111-129 | 保留 | |

## L48-64 13:eeddbae0e00b

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 條目的標題、分類行與四點的寫法；空殼寫「為什麼沒有內容」 | repo tools/cut_content/_index.md；repo rebuild_info/records/_index.md；repo cut_content/code.md | 保留 | |
| 圖與音效在 media/，由工具產生；「供對照」的意思；文字全文寫在條目或連到別處 | repo cut_content/media/_index.md；repo tools/cut_content/media.py；run `python tools/cut_content/media.py check`，66 個素材、0 個問題 | 保留 | |
| 素材行的寫法是檢查工具讀的寫法；整筆空的或全部透明的不必附圖 | repo tools/cut_content/media.py；repo tools/cut_content/test_media.py | 保留 | |
| 編號是驗證時的編號，拆開的加小寫字母；查證過程在同編號的紀錄 | repo rebuild_info/records/_index.md；repo rebuild_info/records/cut_content/C019.md | 保留 | |
| 名稱與分類由 entries.py check 核對 | run `python tools/cut_content/entries.py check`；repo tools/cut_content/entries.py | 保留 | |

## L68-70 3:1bdd118d3f98

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 條目由主題檔擁有，其他文件只放連結 | repo resource_info/fdother.md；repo program_info/battle.md；repo assets/items.md | 保留 | |
| 道具與法術的數值、檔案格式、函式的行為由原本的文件擁有 | repo assets/items.md；repo assets/spells.md；repo resource_info/_index.md；repo program_info/_index.md | 保留 | |
| bug 的現象與成因由 known_bugs.md 擁有 | repo program_info/known_bugs.md | 保留 | |

## L74-74 1:a98faeef80a0

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號連到完整的內容 | run `python tools/cut_content/entries.py check`，0 個問題 | 修改 | 刪去「共 80 條」，數量以總表的列為準 |

## L78-95 18:36b460f20c26

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C001a 沒有使用的密碼畫面：題號、六個小人物、三個空格、100 組資料、圖與畫出畫面的程式都在，沒有呼叫；玩家怎麼操作標明是推論 | repo rebuild_info/records/cut_content/C001.md；repo cut_content/code.md；src src/gfx/rndmenu.c:1057-1103 fd2_render_password_screen | 修改 | 原把「玩家挑選小人物、依序填滿空格」寫成事實；執行檔中沒有讀取按鍵的程式，只能推論 |
| C001b 第四次在地圖上按確認鍵時檢查一次，檢查沒有內容、直接通過 | repo rebuild_info/records/cut_content/C001.md；repo cut_content/code.md | 保留 | |
| C006 範圍標示的亮度可以固定在一個程度，設定從來沒有寫入 | repo rebuild_info/records/cut_content/C006.md；repo cut_content/code.md | 保留 | |
| C008 十種資料處理方式中有四種沒有動畫用到：三種換顏色、一種換整張畫面；九段動畫只用六種 | repo rebuild_info/records/cut_content/C008.md；repo cut_content/code.md | 保留 | |
| C039 戰場的 G 鍵有檢查但沒有動作；城鎮的 G 鍵換音樂，沒有提示 | repo rebuild_info/records/cut_content/C039.md；repo cut_content/code.md | 保留 | |
| C043 找裝備的功能只用來找武器，找防具的一半沒有用到；防禦力由別的程式計算 | repo rebuild_info/records/cut_content/C043.md；repo cut_content/code.md | 保留 | |
| C044 樂曲檔 20 個編號中 5 個是空的，只有城鎮的 G 鍵會輪到，聽到的是上一首重播 | repo rebuild_info/records/cut_content/C044.md；repo cut_content/code.md | 保留 | |
| C045 停止音樂時淡出四秒；後面立刻停下的做法永遠執行不到 | repo rebuild_info/records/cut_content/C045.md；repo cut_content/code.md | 保留 | |
| C046 片頭準備了兩名角色的空間，沒有填入也沒有讀取；兩段對打是錄好的動畫 | repo rebuild_info/records/cut_content/C046.md；repo cut_content/code.md | 保留 | |
| C053 任意縮放並保留透明的繪圖功能能正常運作，沒有呼叫 | repo rebuild_info/records/cut_content/C053.md；repo cut_content/code.md | 保留 | |
| C054 印出數字與字數後等待按鍵的功能，沒有呼叫 | repo rebuild_info/records/cut_content/C054.md；repo cut_content/code.md | 保留 | |
| C061 插播動畫可以不清畫面、不換顏色的設定，六次插播都沒有用 | repo rebuild_info/records/cut_content/C061.md；repo cut_content/code.md | 保留 | |
| C064 炎龍術歸零的三個記錄中，有一個之後不讀不寫 | repo rebuild_info/records/cut_content/C064.md；repo cut_content/code.md | 保留 | |
| C066 電腦評估攻擊時配置一塊沒有讀寫的記憶體；走位時另有同樣大小的一塊記路線 | repo rebuild_info/records/cut_content/C066.md；repo cut_content/code.md | 保留 | |
| C085 兩個音效聲道都能只停止聲音，第二聲道的這個用法沒有用到 | repo rebuild_info/records/cut_content/C085.md；repo cut_content/code.md | 保留 | |
| C101 城鎮游標在酒店時離開商店會結束遊戲；酒店的位置只會開酒店的選單 | repo rebuild_info/records/cut_content/C101.md；repo cut_content/code.md | 保留 | |

## L99-116 18:5ebbd737d1ab

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C002 圓形範圍冒出光點往上飄的特效，沒有呼叫 | repo rebuild_info/records/cut_content/C002.md；repo cut_content/battle_assets.md | 保留 | |
| C004 第 38、45 號場景沒有任何來源會選到；第 8 章的木橋顯示城鎮背景 | repo rebuild_info/records/cut_content/C004.md；repo cut_content/battle_assets.md | 保留 | |
| C005 56 個場景編號中有十號只放透明小圖，也沒有用到 | repo rebuild_info/records/cut_content/C005.md；repo cut_content/battle_assets.md | 保留 | |
| C012 字模「A」完整，寫字時跳過；會顯示的文字沒有用到它 | repo rebuild_info/records/cut_content/C012.md；repo cut_content/battle_assets.md | 保留 | |
| C021 32 個字（23 個字母、5 格英數字、4 個國字）只出現在十頁不顯示的文字 | repo rebuild_info/records/cut_content/C021.md；repo cut_content/battle_assets.md | 保留 | |
| C027 剪影的顏色表替四個法術各備一色、其餘米白，實際都是淡藍色；三處白色剪影也看不到 | repo rebuild_info/records/cut_content/C027.md；repo cut_content/battle_assets.md | 保留 | |
| C042 敵方版的聖光彈動畫完整可播，敵方的光束從左邊飛來，我方的從右邊或下方飛來，沒有敵人會這個法術 | repo rebuild_info/records/cut_content/C042.md；repo cut_content/battle_assets.md；data FDOTHER.DAT[0x1E] | 修改 | 原寫「光彈」飛來；飛來的是光束，之後才變成光球 |
| C047 機甲突擊兵的攻擊動畫 20 格，最後一格停留 0 次而不播，只差一點餘燼 | repo rebuild_info/records/cut_content/C047.md；repo cut_content/battle_assets.md | 保留 | |
| C063a 地圖上的法術閃爍是紅色或淡藍色；另有 10 個法術填了灰綠色，但不會播放 | repo rebuild_info/records/cut_content/C063.md；repo cut_content/battle_assets.md | 保留 | |
| C063b 另外 15 個法術填同一個值，對應的顏色不成一組；預設值的說法標明是推論 | repo rebuild_info/records/cut_content/C063.md；repo cut_content/battle_assets.md | 保留 | |
| C067 三個狀態圖示後面有一個彎起手臂的圖示，沒有顯示的地方 | repo rebuild_info/records/cut_content/C067.md；repo cut_content/battle_assets.md | 保留 | |
| C069 光束砲座的發射動畫依目標數少播開頭幾格，第一格永遠看不到；第 27～29 章 | repo rebuild_info/records/cut_content/C069.md；repo cut_content/battle_assets.md | 保留 | |
| C070 神雷術準備四道落雷，只畫三道 | repo rebuild_info/records/cut_content/C070.md；repo cut_content/battle_assets.md | 保留 | |
| C072 光束與砲擊的五個音效中，不到 0.1 秒的一個沒有播放點 | repo rebuild_info/records/cut_content/C072.md；repo cut_content/battle_assets.md | 保留 | |
| C087a 浮空大陸消失的動畫有三格沒有播放：白色剪影、變淡的第一格與最後一格 | repo rebuild_info/records/cut_content/C087.md；repo cut_content/battle_assets.md | 保留 | |
| C095 七個永遠可以選的選項也畫了紅底圖示 | repo rebuild_info/records/cut_content/C095.md；repo cut_content/battle_assets.md | 保留 | |

## L120-138 19:34dfbaf28275

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C003 同名的另一個惡魔有四個表情的頭像與紫帽紫袍的小圖，沒有出場 | repo rebuild_info/records/cut_content/C003.md；repo cut_content/units.md | 保留 | |
| C013 凱拉斯 20 級會列入轉職名單；聖戰士形態沒有自己的圖，轉職時遊戲停住 | repo rebuild_info/records/cut_content/C013.md；repo cut_content/units.md | 保留 | |
| C015 出場紀錄有一項每筆都有值、絕大多數是 1，遊戲不讀；用途判斷不出來 | repo rebuild_info/records/cut_content/C015.md；repo cut_content/units.md | 保留 | |
| C016 出場紀錄有兩個欄位全部是 0，也沒有程式讀 | repo rebuild_info/records/cut_content/C016.md；repo cut_content/units.md | 保留 | |
| C022 目標規則有四種，「只選電腦操作的友軍」沒有法術、道具或指令使用 | repo rebuild_info/records/cut_content/C022.md；repo cut_content/units.md | 保留 | |
| C032 五位店員有戰鬥能力而不出場；前四位相同，每級 HP 500 是最高，神秘商店老闆和村民相近 | repo rebuild_info/records/cut_content/C032.md；repo cut_content/units.md | 保留 | |
| C050 藍髮綠披肩的小圖沒有出場；沒有名字與自己的頭像；迪恩之說標明是猜測 | repo rebuild_info/records/cut_content/C050.md；repo cut_content/units.md | 保留 | |
| C051 第 0x1F 號法術沒有名字，數值同熾炎刀，沒有人會；給鐵諾後顯示 MP 26，播放他的劍技動作 | repo rebuild_info/records/cut_content/C051.md；repo cut_content/units.md | 保留 | |
| C055 「不能行動」的旗標有三處檢查、沒有程式設定；麻痺是另一個欄位 | repo rebuild_info/records/cut_content/C055.md；repo cut_content/units.md | 保留 | |
| C058a 行動模式 0～11 中只有 6 號沒有行為，也沒有單位使用 | repo rebuild_info/records/cut_content/C058.md；repo cut_content/units.md | 保留 | |
| C059 凱拉斯的魔戰士與米亞斯多德的忍者有成長數值，沒有轉職道具，戰鬥圖是空的 | repo rebuild_info/records/cut_content/C059.md；repo cut_content/units.md | 保留 | |
| C068a 盜賊有裝備規定，但我方沒有盜賊，也沒有人能轉職成盜賊 | repo rebuild_info/records/cut_content/C068.md；repo cut_content/units.md | 保留 | |
| C090 蘭斯洛特不列入轉職名單；兩個轉職形態有成長數值而沒有小圖，龍騎士的戰鬥圖與頭像也是空的 | repo rebuild_info/records/cut_content/C090.md；repo cut_content/units.md | 保留 | |
| C093 角色資料在編號與道具欄之間有一格，建立時填 0，之後不變也沒有用途 | repo rebuild_info/records/cut_content/C093.md；repo cut_content/units.md | 保留 | |
| C097 雷龍與暗黑龍的頭像只有底色；中毒訊息會用到；結局悠妮的道別借用雷龍的頭像 | repo rebuild_info/records/cut_content/C097.md；repo cut_content/units.md | 保留 | |
| C102 龍的種族名與四件裝備名只會出現在狀態畫面，而龍的狀態畫面打不開 | repo rebuild_info/records/cut_content/C102.md；repo cut_content/units.md | 保留 | |
| C103a 最後一個職業之後有兩個編號，名稱空白、復活費用表有格子，沒有單位使用 | repo rebuild_info/records/cut_content/C103.md；repo cut_content/units.md | 保留 | |

## L139-139 1:4aad26538e5a

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C104 角色資料在狀態與掉落物之間空著一小段，不填也不看，留著記憶體原本的內容 | repo rebuild_info/records/cut_content/C104.md；repo cut_content/units.md；src src/include/common.h:664-700 runtime_char；src src/battle/btl_init.c:234-240 fd2_init_runtime_char_for_battle | 修改 | 新增的條目 |

## L143-158 16:6296e9a27a78

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C019a 五件敵人武器在七種我方職業有裝備資格，玩家拿不到；轉職成英雄的索爾能裝備光束劍 | repo rebuild_info/records/cut_content/C019.md；repo cut_content/items.md | 保留 | |
| C019b 匕首 200、盜賊匕首 2000、水之袍 24000、修理套件 1000，沒有店賣，只有敵人帶著 | repo rebuild_info/records/cut_content/C019.md；repo cut_content/items.md | 保留 | |
| C025 名稱「11」「22」的道具照抄短劍，「22」的價格是 70；沒有人帶，也拿不到 | repo rebuild_info/records/cut_content/C025.md；repo cut_content/items.md | 保留 | |
| C026 215 個道具編號中有連續十五號沒有名稱，數值同短劍，沒有任何來源 | repo rebuild_info/records/cut_content/C026.md；repo cut_content/items.md | 保留 | |
| C048 四件有名稱與數值的裝備沒有單位帶，也拿不到；小刀與龍神鎧甲可裝備，防禦力 300 並列最高 | repo rebuild_info/records/cut_content/C048.md；repo cut_content/items.md | 保留 | |
| C049 寶物是 0 元時的兩句訊息；地圖上拿得到的寶物沒有 0 元的 | repo rebuild_info/records/cut_content/C049.md；repo cut_content/items.md | 保留 | |
| C065 武器特效 1 號沒有使用，0 號是沒有特效；攻擊結果的記錄也有一個空格 | repo rebuild_info/records/cut_content/C065.md；repo cut_content/items.md | 保留 | |
| C068b 刀劍與槍矛之間有一種只准盜賊使用的類型，沒有道具；盜賊匕首歸在刀劍 | repo rebuild_info/records/cut_content/C068.md；repo cut_content/items.md | 保留 | |
| C076 第 15 章開場的一名獸人的掉落資料有一格內容不對，藍寶石（賣價 15000）拿不到，也沒有訊息；填錯位置標明是推論 | repo rebuild_info/records/cut_content/C076.md；repo cut_content/items.md；data FDFIELD.DAT+0x16333-0x1634C | 修改 | 原把「資料填錯了一格」寫成事實 |
| C079 第 25 章開場六名友軍龍人之一帶 15000 元，玩家不能攻擊友軍，被敵人打倒也不給 | repo rebuild_info/records/cut_content/C079.md；repo cut_content/items.md | 保留 | |
| C088 職業裝備表每列最後的數字都是 1，沒有程式讀 | repo rebuild_info/records/cut_content/C088.md；repo cut_content/items.md | 保留 | |
| C094 215 件道具的資料最後一格都是 0，沒有程式讀 | repo rebuild_info/records/cut_content/C094.md；repo cut_content/items.md | 保留 | |
| C096 第 1、2 章寶物表多出事件、光之杖、光之斧與 0 元金錢，沒有對應的格子；兩把武器正常最早在第 26、21 章取得 | repo rebuild_info/records/cut_content/C096.md；repo cut_content/items.md | 保留 | |
| C099a 第 16 章的蜜蒂與八名士兵、第 17 章的八名士兵帶解毒劑，電腦不會使用 | repo rebuild_info/records/cut_content/C099.md；repo cut_content/items.md | 保留 | |

## L159-159 1:37cf3cc72dd4

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C105 的名稱、分類與白話說明 | repo cut_content/items.md；run `python tools/cut_content/entries.py check` 比對總表與紀錄 | 改成連結 | 新增條目 |

## L163-181 19:bb283941a40f

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C017 第 1～6 章各有一句索爾的台語，不會顯示；第 7 章起沒有 | repo rebuild_info/records/cut_content/C017.md；repo cut_content/story.md | 保留 | |
| C024a 每一章都有畫好卻不在任何地圖出現的圖磚；帳篷、吊橋、房間與管線牆的章號 | repo rebuild_info/records/cut_content/C024.md；repo cut_content/story.md | 保留 | |
| C029 圖磚設定的第四格全部是 0，會抄出來但沒有人讀 | repo rebuild_info/records/cut_content/C029.md；repo cut_content/story.md | 保留 | |
| C035 序章第二景的名單有五名夥伴、十種敵人各一與三名士兵沒有出場，對話也沒有提到 | repo rebuild_info/records/cut_content/C035.md；repo cut_content/story.md | 保留 | |
| C036 序章結尾淡出之後還有一頁三句對話沒有播出 | repo rebuild_info/records/cut_content/C036.md；repo cut_content/story.md | 保留 | |
| C057 90 個戰場事件的最後五個是空的，也沒有任何一章使用 | repo rebuild_info/records/cut_content/C057.md；repo cut_content/story.md | 保留 | |
| C060 共用文字的第一頁是 0～9 與 A～Z 共 36 個字，沒有畫面顯示 | repo rebuild_info/records/cut_content/C060.md；repo cut_content/story.md | 保留 | |
| C073 第 1 章有三名獸人隊長與四名士兵沒有出場，都是 1 級的敵人，對話沒有提到獸人 | repo rebuild_info/records/cut_content/C073.md；repo cut_content/story.md | 保留 | |
| C074 第 10 章的圖磚有 4×4 格的大火球，地圖與劇情都沒有用 | repo rebuild_info/records/cut_content/C074.md；repo cut_content/story.md | 保留 | |
| C075 第 14 章有五名 17 級獸人設成不出場，資料與同伴相同 | repo rebuild_info/records/cut_content/C075.md；repo cut_content/story.md | 保留 | |
| C077 第 23 章八批援軍的中間四批共 24 名不出場；第 13、22 回合只有演出而沒有人 | repo rebuild_info/records/cut_content/C077.md；repo cut_content/story.md | 保留 | |
| C078 第 2～27 章各有一筆城鎮資料，第 23～25 章三筆空白，這三章沒有城鎮 | repo rebuild_info/records/cut_content/C078.md；repo cut_content/story.md | 保留 | |
| C081 第 28 章開場兩批敵人出現後有一段沒有顯示的對話，說話的是兩名機甲隊長、悠妮、索爾與約拿 | repo rebuild_info/records/cut_content/C081.md；repo cut_content/story.md | 保留 | |
| C082a 第 8 章第 2～7 回合每回合來兩名騎兵；第 1、8、9、10 回合的四批共八名沒有排進行程 | repo rebuild_info/records/cut_content/C082.md；repo cut_content/story.md | 保留 | |
| C083 第 27 章結尾悠妮往上走兩格後，資料另有面向上方停留的動作，因組數是 1 而不演 | repo rebuild_info/records/cut_content/C083.md；repo cut_content/story.md | 保留 | |
| C084 第 1 章副標題「孤島」只會在戰況列表顯示，而列表最早是第二章羅德鎮 | repo rebuild_info/records/cut_content/C084.md；repo cut_content/story.md | 保留 | |
| C089 草地與岩地的魔法陣放在第 1、3、12、13、14、15、18 章的圖磚，沒有地圖使用；石板地版在第 21～23 章 | repo rebuild_info/records/cut_content/C089.md；repo cut_content/story.md | 保留 | |

## L182-182 1:56b586328a09

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C107 的名稱、分類與白話說明 | repo cut_content/story.md；run `python tools/cut_content/entries.py check` 比對總表與紀錄 | 改成連結 | 新增條目 |

## L186-197 12:b9030e51d507

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除了城鎮的 G 鍵，沒有除錯鍵、作弊碼與啟動參數 | repo cut_content/code.md；repo rebuild_info/records/kb/cut_content/code.md | 保留 | |
| 除了密碼錯誤的訊息，沒有未被引用的遊戲文字 | repo cut_content/code.md；repo rebuild_info/records/kb/cut_content/code.md | 保留 | |
| ANI.DAT 的 9 段動畫都會播放 | repo cut_content/battle_assets.md；repo rebuild_info/records/kb/cut_content/battle_assets.md | 保留 | |
| 111 個音效取樣中有 110 個有播放點，例外是 C072 | repo cut_content/battle_assets.md；repo rebuild_info/records/kb/cut_content/battle_assets.md | 保留 | |
| 32 名角色都能加入隊伍 | repo cut_content/units.md；repo rebuild_info/records/kb/cut_content/units.md | 保留 | |
| 35 個有名稱的法術都有單位會 | repo cut_content/units.md；repo rebuild_info/records/kb/cut_content/units.md | 保留 | |
| 23 章的神秘商店都進得去，貨也買得到 | repo cut_content/items.md；repo rebuild_info/records/kb/cut_content/items.md | 保留 | |
| 道具用到的 20 種使用效果都有處理的程式 | repo cut_content/items.md；repo rebuild_info/records/kb/cut_content/items.md | 保留 | |
| 33 張地圖都會載入 | repo cut_content/story.md；repo rebuild_info/records/kb/cut_content/story.md | 保留 | |
| 106 段過場腳本都會播放 | repo cut_content/story.md；repo rebuild_info/records/kb/cut_content/story.md | 保留 | |

## L201-238 37:0c538d86af00

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排除清單的 34 條都查證過，不屬於三類 | run `python tools/cut_content/entries.py check`；repo GLOSSARY.md:111-129 | 保留 | |
| C007 最後兩筆是填空位的紀錄，沒有專屬的位置與出場時機 | repo rebuild_info/records/cut_content/C007.md | 保留 | |
| C009 四個位元組全部是 0；保留位元組的說法標明是推論 | repo rebuild_info/records/cut_content/C009.md | 保留 | |
| C010 畫出來與面板印好的空血槽逐點相同，面板打開時看得到 | repo rebuild_info/records/cut_content/C010.md | 保留 | |
| C011 音效在一般攻擊時聽得到；標記的由來標明是推論 | repo rebuild_info/records/cut_content/C011.md | 保留 | |
| C014 角色編號是出場名單的複本；只有第 29 章的四個我方位置多填了盜賊 | repo rebuild_info/records/cut_content/C014.md | 保留 | |
| C018 第一次畫的是一般血條，馬上被完全蓋掉 | repo rebuild_info/records/cut_content/C018.md | 保留 | |
| C019c 雷神鞭等十件都由會出場的敵人或友軍使用 | repo rebuild_info/records/cut_content/C019.md | 修改 | 名稱原寫「其餘十件」，單獨看不出是哪些，改成舉出一件 |
| C020 第 25、26 章的龍人法師與第 29 章的暗黑龍會咒殺術 | repo rebuild_info/records/cut_content/C020.md | 保留 | |
| C023 364 筆填充大多逐 byte 相同，其餘只差少數欄位 | repo rebuild_info/records/cut_content/C023.md | 保留 | |
| C024b 1672 格在別處看得到同樣的圖，1296 格是單色或全透明 | repo rebuild_info/records/cut_content/C024.md | 保留 | |
| C028 同樣的剪影在單獨待機回復時看得到，回復照常 | repo rebuild_info/records/cut_content/C028.md | 保留 | |
| C030 最後四組在圖檔尾端，沒有單位編號對應 | repo rebuild_info/records/cut_content/C030.md | 保留 | |
| C031 共用的圖在別家店看得到 | repo rebuild_info/records/cut_content/C031.md | 保留 | |
| C033 存檔欄位是固定大小，尾端沒有對應的內容 | repo rebuild_info/records/cut_content/C033.md | 保留 | |
| C034 是電腦挑選恢復對象的 bug，沒有內容看不到 | repo rebuild_info/records/cut_content/C034.md | 保留 | |
| C037 我方沒有人會咒殺術，演出固定照敵方的位置 | repo rebuild_info/records/cut_content/C037.md | 保留 | |
| C038 得到什麼在換之前已經說過，沒有找到準備好的台詞 | repo rebuild_info/records/cut_content/C038.md | 保留 | |
| C040 戰場選單讀入存檔後沒有檢查，是 bug，沒有內容因此缺少 | repo rebuild_info/records/cut_content/C040.md | 保留 | |
| C041 單獨一條返回指令，沒有編號、名稱或資料 | repo rebuild_info/records/cut_content/C041.md | 保留 | |
| C052 與使用中的處理程式逐條相同 | repo rebuild_info/records/cut_content/C052.md | 保留 | |
| C056 與使用中的標題圖逐 byte 相同 | repo rebuild_info/records/cut_content/C056.md | 保留 | |
| C058b 行動模式存在 4 位元，12～15 是剩下的範圍 | repo rebuild_info/records/cut_content/C058.md | 保留 | |
| C062 劍技不查法術處理表，那一格是神恩術的處理程式 | repo rebuild_info/records/cut_content/C062.md | 保留 | |
| C071 14 個欄位沒有地形對應，每一列都填 1 | repo rebuild_info/records/cut_content/C071.md | 保留 | |
| C080 指到第 28 章的事件，觸發也不放敵人、不顯示對話；填錯與否分不出來，所以不寫成填錯 | repo rebuild_info/records/cut_content/C080.md | 保留 | |
| C082b 21 筆騎兵用幾乎相同的資料填滿名單 | repo rebuild_info/records/cut_content/C082.md | 保留 | |
| C086 呼叫只取人數；名單由另一處呼叫取得 | repo rebuild_info/records/cut_content/C086.md | 保留 | |
| C087b 圖集最後一格全透明 | repo rebuild_info/records/cut_content/C087.md | 保留 | |
| C091 與使用中的表逐 byte 相同；編譯器留下的說法標明是推論 | repo rebuild_info/records/cut_content/C091.md | 保留 | |
| C092 編號只有 0 與 2，沒有第三種畫法的跡象 | repo rebuild_info/records/cut_content/C092.md | 保留 | |
| C098 MP 是 0、施法圖是空的、電腦對劍技評 0 分 | repo rebuild_info/records/cut_content/C098.md | 保留 | |
| C099b 封咒杖、力量藥水與冰之眼玩家都拿得到；C099a 的解毒劑則是帶著的人不會用，玩家也拿不到 | repo rebuild_info/records/cut_content/C099.md；repo cut_content/items.md | 修改 | 補上與 C099a 的分界 |
| C100 三種法術的施法距離是 0，目標就是施法者那一格 | repo rebuild_info/records/cut_content/C100.md | 保留 | |
| C103b 空白頁沒有對應的道具、法術或章節 | repo rebuild_info/records/cut_content/C103.md | 保留 | |

## L239-241 3:8e45b3dfc03e

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C106、C108、C109 列入排除清單的理由 | repo rebuild_info/records/cut_content/C106.md；repo rebuild_info/records/cut_content/C108.md；repo rebuild_info/records/cut_content/C109.md；run `python tools/cut_content/entries.py check` 比對清單與紀錄 | 修改 | 新增三列 |
