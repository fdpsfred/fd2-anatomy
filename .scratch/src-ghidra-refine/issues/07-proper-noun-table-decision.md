# 專有名詞識別字對照表定案

Type: grilling
Status: resolved
Blocked by: 06

## Question

逐項審核「專有名詞識別字盤點」產出的對照表草案與拼音規則（[06-proper-noun-draft.md](../assets/06-proper-noun-draft.md)，含「待定案的決策點」），定案後寫進 `GLOSSARY.md`。

## 已定（審核前由使用者決定）

- 人名識別字採西方原名，不用拼音（草案中的拼音人名作廢）。待本票決定：沒有可辨識原名的名字怎麼寫、地名是否同樣還原原名（如亞述 → Assyria）。
- 草案「待定案的決策點」第 4 項：遊戲字模的「袪麻術」（衣字旁，袖口之意）與「麻庳術」（广字頭）都是原版用錯的近似字，正確字為「祛」（示字旁，去除之意）與「痹」（疒字頭）；定案時需決定 GLOSSARY 與註解用哪一套。

## Comments

### 審核第 1 輪已定

- 沒有可辨識原名的人名：全部給一個本專案自訂的西式拼寫（不用 x、q、zh 等拼音寫法），逐名定案；GLOSSARY 註明無官方依據。
- 地名的專名部分與人名同規則；類別字意譯、描述性地名整體意譯照草案。
- 中文名一律以遊戲字模為正本；袪、庳只在 GLOSSARY 該條註明正確字為祛、痹；知識庫翻新時改回遊戲字。
- 精靈契印 `SPIRIT_PACT_SEAL`；暗邪鬼改 `DARK_WRAITH`（`FIEND` 專屬魔神）。
- 空槽 `UNUSED_xx`、佔位字串 `PLACEHOLDER_xx`、同名單位依陣營加字尾，照草案。
- 淒煌斬 `BLEAK_RADIANCE_SLASH`、職業 0x1A `UNKNOWN` 照草案。
- 章節 `CH01`–`CH30`，chapter_id 0 = `CH01`。
- GLOSSARY 只放命名規則與特例條目，完整對照表放 `assets/proper_nouns.md`（修改「終點與基本原則」對照表放置處的決定）。

### 使用者質疑的三個名稱（以遊戲字模點陣核對）

- 激水炮：道具 0x54 名稱頁字模為 激(0x00F1) 水(0x009E) 炮(0x00ED)，第二字點陣為「水」，與光束炮的「光」(0x0091) 不同；整個 FDTXT.DAT 沒有「激光」字串。0x54 是水魔神（unit 0x7B）的天生武器，第 17、30 章水魔神身上帶著。
- 勒皮：道具 0xB9 名稱頁字模為 勒(0x0043) 皮(0x011B)。30 章 char_spawn_records 沒有任何單位帶著，拾取點也沒有。
- 愛爾夫森林：只出現一次，在 FDTXT entry 11（第 11 章）貝克威的台詞「雖然這愛爾夫森林是我的家鄉」，前一句是精靈族長老代表精靈族道謝。

## Answer

定案。完整對照表 [`assets/proper_nouns.md`](../../../assets/proper_nouns.md)（446 筆），識別字正本 `tools/proper_noun_inventory/data/proper_nouns.tsv`（取代盤點時的 `draft.tsv`），命名規則與特例寫進 `GLOSSARY.md`「專有名詞」一節。

- **人名與地名**：能辨識西方原名者用原名（`LANCELOT`、`SOPHIA`、`CANAAN_III`、`ASSYRIA_FOREST`…），其餘用本專案的自訂拼寫（`HANNO`、`MIASTOD`、`SERA_VILLAGE`…），GLOSSARY 註明無官方依據；拼音規則整段作廢。地名類別字意譯、描述性地名整體意譯；音譯詞還原原意：愛爾夫森林 `ELF_FOREST`、艾斯島 `ICE_ISLAND`。
- **中文正本**：一律以遊戲字模為正本（袪麻術、麻庳術、激水炮、火燄、祭司袍…），錯字只在 GLOSSARY 註明正確字；知識庫的不同寫法在知識庫翻新時改回。
- **一詞多義**：精靈 種族 `ELF`、精靈契印 `SPIRIT_PACT_SEAL`；`FIEND` 專屬魔神，暗邪鬼改 `DARK_WRAITH`。
- **其餘照草案**：空槽 `UNUSED_xx`／`PLACEHOLDER_xx`、陣營字尾、`CH01`–`CH30`（chapter_id 0 = `CH01`）、淒煌斬 `BLEAK_RADIANCE_SLASH`、職業 0x1A `UNKNOWN`、勒皮 `TANNED_HIDE`。
- **放置處**：GLOSSARY 只放規則與特例條目，全表放 `assets/proper_nouns.md`（修改「終點與基本原則」中「對照表放 GLOSSARY.md」的決定）。
- 對照表的「src／知識庫既有寫法」欄即待修正清單：知識庫部分在知識庫翻新時處理，src/ 註解部分在逐函式 asm review 時處理。
