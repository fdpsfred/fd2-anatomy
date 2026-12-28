# 106: src/ 與 Ghidra 中英文以外的文字

Status: resolved
Blocked by: 105, 107

## What to build

使用者要求（2026-12-27）：檢查 src/ 與 Ghidra，除了遊戲專有名詞可以是中文以外，還有哪些地方寫成英文以外的文字，並且修正。

規定的正本是 `rebuild_info/src_conventions.md`「真相來源與語言」：註解、識別字、型別名、欄位、標籤、plate 等一律英文；唯一例外是註解提到遊戲專有名詞時寫中文原名，識別字中的專有名詞用 `assets/proper_nouns.md` 的識別字。

兩部分都要做：

1. **中文、日文等文字**：`tools/english_check/english_check.py` 列得出來。除了待處理的，也要檢查放行的與字串常數，確認放行得對。
2. **用英文字母寫的非英文**（拼音、中文詞直接音譯、其他語言的單字）：工具抓不到，要逐一判斷每個識別字與每段註解。`GLOSSARY.md` 所訂的人名、地名自訂拼寫（例如 `HANNO`）是規定的寫法，不算。

## Acceptance criteria

- [x] `python tools/english_check/english_check.py`（不加範圍選項）沒有待處理；放行的段落逐筆確認真的是遊戲專有名詞，字串常數逐筆確認是遊戲資料
- [x] 工具的涵蓋範圍已核對：src/ 的檔名與資料夾名、Ghidra 中使用者能編輯而工具沒有收集的文字、不屬於中日韓文字的其他非 ASCII 字元，都有檢查結果；有缺口就補工具（tdd）
- [x] src/ 與 Ghidra 的每一個識別字（函式、全域、參數、區域變數、型別、欄位、enum 成員、常數、巨集、標籤）與每一段註解都判斷過有沒有用英文字母寫的非英文；全部逐一判斷，不抽查，判斷結果有紀錄可查。與對照表識別字不同的專有名詞拼寫也在內
- [x] 找到的都已修正，src/、Ghidra、知識庫三邊同名；改名的函式與全域在工具資料與文件中的舊名一併更新，不留斷掉的引用
- [x] 外部函式庫（AIL、CRT）的原廠名稱不改；我們自己加在上面的註解仍要是英文
- [x] 依 `rebuild_info/verification.md` 過完適用的關卡，FD2.EXE 與 baseline 相同；Ghidra 沒有 error bookmark，已存檔並重新匯出快照
- [x] Comments 附清單：找到哪些、各改成什麼，以及判斷後保留的與理由

依據：[spec](../spec.md)。

## Comments

判斷準則、保留的寫法與理由的正本是 [`rebuild_info/records/language/non_english_text.md`](../../../rebuild_info/records/language/non_english_text.md)，全部名稱與註解的清單以 `tools/english_check/list_text.py` 重新產生。

### 結論

- 識別字沒有拼音、音譯或其他語言的單字，專有名詞的拼寫都與對照表相同，所以沒有改名。
- 要修正的都在註解：遊戲名詞寫成英文或羅馬拼寫（改成中文名）、寫了去掉前綴的半截識別字（補全），以及兩處把中文名詞用在別的意思上（移動消耗表第 0 列寫成「龍」、神秘商店的招牌寫成職業名「？？？」）。
- `chevt1.c` 1020、1095、1117 行的 royal guard 會誤指禁衛軍，第 7 章實際是守備軍與王國軍，一併改正；`rndmenu.c`、`orphan.c` 的 small people 是從「小人」直譯，改成 small human figures。
- 字串常數全部是原版字串或內嵌組語；非 ASCII 字元除了中文名之外只有標點。
- `tools/english_check/` 補上原本沒有收集的檔名與資料夾名、CJK 以外的字母、function definition 註解、程式名稱、program option、property map 與外部符號；補上後沒有新的待處理。

### 找到並修正的（行號是修改後 src/ 的；函式與全域標頭的修改同步到 Ghidra 的 plate）

- `src/anim/aniend.c`：327 行 Sol → 索爾
- `src/anim/aniui.c`：768 行 the TELEPORT spell → 傳送術
- `src/battle/battle.c`：120 行 the teleport staff → 傳送法杖
- `src/battle/btl_aisc.c`：246、402 行 龍 → JOB_NONE
- `src/battle/btl_turn.c`：354 行 protagonist → protagonist 索爾
- `src/field/chend1.c`：55 行 the turn 3 bandits → the 盜賊 of turn 3；431 行 soldier → 士兵；464 行 CANAAN_III → UNIT_CANAAN_III；465 行 SOPHIA → CHAR_SOPHIA；662 行 elves → 精靈；796 行 soldiers → 士兵；1024、1030 行 Banarosia → 巴拿羅西亞
- `src/field/chend2.c`：73 行 Deathly Silence → 死亡般的沈寂；687 行 Judgment of Flame → 火焰的審判；696 行 dragonkin → 龍人；760 行 The Unknown Corridor → 未知的迴廊；863 行 Crossroads of Fate → 命運的交會點；998 行 The Seeker → 探索者；1029 行 In the Boundless Darkness → 無邊的黑暗之中；1161 行 Final Chapter of the Legend → 傳說的終章
- `src/field/chevt1.c`：246 行 pirate → 盜賊；247 行 pirate leader → 盜賊頭目；247 行 men → 盜賊；251 行 THIEF_BOSS → 盜賊頭目；252 行 THIEF → 盜賊；297、979、1113 行 soldiers → 士兵；382 行 bandits → 盜賊；829、831 行 KATNA → 卡特那；836 行 KATNA's → 卡特那's；1020 行 guard → garrison；1095、1117 行 royal guard → kingdom troops；1112 行 an assault cavalry → a 突擊騎兵；1473 行 king → 卡納恩三世；1499、1502 行 EARTH_FIEND → 地魔神；1504 行 EARTH_FIEND's → 地魔神's；1505 行 GOLD_BADGE → 黃金徽章；1902、1907、1909、1911 行 Banarosia → 巴拿羅西亞；1910 行 Kailas → 凱拉斯
- `src/field/chevt2.c`：78 行 devil → 魔鬼；84 行 devils → 魔鬼；122、130 行 Sara → 莎拉；287、288、293 行 mech captain → 機甲隊長；736 行 mech captains → 機甲隊長；1019 行 MECH_CAPTAINs → 機甲隊長；1159、1166、1170 行 Yuni → 悠妮；1183 行 the non-Yuni path → the path of the other characters；1521、1523 行 SKY_FIEND → 空魔神；1528 行 SKY_FIEND's → 空魔神's
- `src/field/chpost.c`：11 行 Rhode Town → 羅德鎮；81、88、97 行 Miastod → 米亞斯多德；85 行 Shan → 珊；314、321、333、335 行 Banarosia → 巴拿羅西亞；435、443、452、476 行 Sylpha → 希爾法；435、443、452 行 Roland → 羅蘭；474 行 Hanno → 哈諾；477、591、593、602、638、639、657、681、691、700 行 Yuni → 悠妮；508 行 Karis → 卡里斯；508 行 Rodman → 羅德曼；512 行 Mech Captain → 機甲隊長；552、559、569 行 Saint Kolas → 聖寇拉斯；556 行 Kailas → 凱拉斯；591、593、602 行 Azimegi → 亞齊梅吉；628 行 the protagonist → 索爾；679、689 行 the Sky Fiend → 空魔神；680、700 行 Sol → 索爾；690 行 the lord, Sol → 索爾；694 行 Yuni's → 悠妮's；700 行 Sky Fiend → 空魔神
- `src/gfx/blittile.c`：160 行 the earthquake spell's → 碎岩術, 地震術 and 裂地術
- `src/gfx/rndmenu.c`：1046 行 people → human figures
- `src/gfx/rndstat.c`：909 行 Mitti → 蜜蒂
- `src/include/ui_menu.h`：29 行 ？？？（職業名，這裡指的是招牌）→ the town menu shows it as three question marks
- `src/spell/spell.c`：194 行 Earthquake family → 碎岩術, 地震術, 裂地術
- `src/spell/spellcin.c`：522 行 TELEPORT → 傳送術；1553 行 the earthquake spell → 碎岩術, 地震術 and 裂地術；1566 行 The earthquake spell → 碎岩術, 地震術, 裂地術
- `src/table/orphan.c`：18 行 people → human figures
- `src/ui_menu/cursor.c`：218 行 the teleport spell → 傳送術
- `src/ui_menu/menu.c`：182 行 the swamp monster → 沼澤怪物；183 行 a dragon → of race 龍；359 行 DRAGON_KNIGHT → JOB_DRAGON_KNIGHT；360 行 GLADIATOR → JOB_GLADIATOR；361 行 DAKSE → 達克塞；371 行 MITTI, RODMAN → CHAR_MITTI, CHAR_RODMAN；371 行 TINO_SWORD_MASTER → CHAR_TINO_SWORD_MASTER
- `src/ui_menu/status.c`：613 行 the Teleport Staff → 傳送法杖；614 行 Sylpha → 希爾法；1122 行 悠妮's summoner path → 悠妮 to become a 召喚師；1144 行 the teleport spell → 傳送術
- `src/util/misc.c`：154、217、311、319 行 the lord → 索爾；337 行 Yuni → 悠妮；337 行 Azimegi → 亞齊梅吉

### 判斷後保留的

- bandits、villagers、the three dragons、mercenary band、mech reinforcements／mech units：統稱，對照表沒有這個名詞。
- kingdom soldiers／troops、royal garrison、royal-army squad captain、the king's pardon、the princess's pardon：描述所屬或轉述對話的一般名詞與稱謂。
- teleport effect／test／destination、heal、fire、silence、recover、diamond、spears、lances、war hammers、第 25 章的 earthquake：一般單字，不指某個法術或道具。
- `_27__ch15_eye_gem_drop`、`_29__ch17_eye_gem_drop`、`_35__ch23_mech_boss_defeat`：是英文，只是不夠精確，已記入第 48 張。
- AIL 與 CRT 的原廠名稱、LE loader 與 Ghidra 產生的文字、標點 `—`、`→`、`‘ ’`。
- 知識庫的 `Dakuse`（`rebuild_info/equivalence/rules.md`）不在 src/ 與 Ghidra 的範圍，屬第 47 張。
