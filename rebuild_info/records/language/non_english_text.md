# src/ 與 Ghidra 中英文以外的文字

規定的正本是 [`src_conventions.md`](../../src_conventions.md)「真相來源與語言」。判斷者：agent，全部逐筆讀過：約 7800 個名稱、6300 則註解、1261 段放行的中文（相同文字與上下文只算一段）、737 個 src/ 字串常數。除了本文列出的，每一筆都是英文。

## 判斷的範圍

全部名稱與註解的清單由 `python tools/english_check/list_text.py` 產生，中文段落與字串常數由 `python tools/english_check/english_check.py` 列出（`segments.tsv`）。範圍是 src/ 的檔名、資料夾名、識別字、內嵌組語中的名稱、註解與字串常數，以及 Ghidra 中每一筆使用者能編輯的文字；LE loader 與 Ghidra 自己產生的文字（fixup 標籤與註解、`IMAGE_LE_*` 型別、program option）不是我們寫的，只看有沒有英文以外的文字。

## 結論

- **識別字**：沒有拼音、音譯或其他語言的單字。專有名詞的自訂拼寫都與 [`assets/proper_nouns.md`](../../../assets/proper_nouns.md) 相同。
- **註解**：沒有拼音或其他語言的句子。用英文或羅馬拼寫寫出的遊戲名詞一律寫成對照表的中文名。
- **放行的中文**：每一段都確實指該遊戲名詞。與對照表同字、但不是在指那個名詞的不能放行：移動消耗表第 0 列屬於 `JOB_NONE`，不能寫「龍」；商店招牌的三個問號不能寫成職業名「？？？」。
- **字串常數**：全部是原版的字串（檔名、訊息）或內嵌組語，沒有中文。
- **非 ASCII 字元**：src/ 只有破折號 `—`；Ghidra 有 `—`、`→`，以及 LE loader 說明文字中的引號 `‘ ’`。都是標點，不屬於任何語言，保留。

## 註解中的名詞怎麼分

- 指對照表中某一筆的，寫中文名：人名、敵我軍單位、道具、法術、職業、章節副標題、地名。單位名用在複數（八個士兵、六個魔鬼、第二波的六個盜賊）也一樣；前面加所屬軍隊的描述時，只有單位名寫中文（coast guard 士兵）。
- 註解要指識別字時寫完整的識別字（`UNIT_CANAAN_III`、`JOB_GLADIATOR`），不寫去掉前綴的半截。
- 對照表沒有的統稱與一般名詞寫英文。

## 保留的英文與理由

| 寫法 | 理由 |
| --- | --- |
| bandits、pirates | 劇情中的統稱（強盜、海盜），對照表沒有這個名詞；指某個出場群組的盜賊時寫盜賊 |
| villagers | 男村民、女村民兩種單位的統稱 |
| the three dragons、dragons | 火龍、雷龍、暗黑龍的統稱 |
| kingdom soldiers、kingdom troops、royal garrison、royal-army squad captain | 描述所屬軍隊或職務的一般名詞，不是指某一種單位 |
| the king's pardon、the princess's pardon、the king | 轉述對話內容的稱謂，不是用來指出哪一筆角色或單位 |
| mercenary band | 主角一行人的統稱 |
| mech reinforcements、mech units | 機甲突擊兵、機甲射手等的統稱 |
| teleport effect、teleport destination、teleport test | 指移動效果本身；同時包含法術傳送術與道具傳送法杖 |
| heal、fire、silence、recover、diamond 等 | 一般動詞或名詞，與法術同字但不指那個法術 |
| spears、lances、war hammers | 武器的分類，不是單一道具 |
| earthquake（第 25 章的畫面震動與它的音效） | 指劇情中的地震；指法術時寫碎岩術、地震術、裂地術 |
| `..._eye_gem_drop`、`..._mech_boss_defeat` 等函式名 | 是英文；只是不夠精確，名稱是否合乎行為不屬於語言問題 |
| AIL 與 CRT 的名稱、縮寫 | 原廠的名稱，不改 |
