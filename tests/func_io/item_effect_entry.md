# 道具效果表查表

`fd2_get_item_effect_entry(item_id)`（`src/table/table.c`）回傳 `data_fd2_battle_item_effect_table` 中道具 `item_id` 那一筆的位址（0x4E56F 讀參數、0x4E572 `MOV EDX,0x17`、0x4E577 `MUL EDX`、0x4E579 `LEA EDX,[0x602AD]`、0x4E57F `ADD EAX,EDX`）。函式只算位址，不讀表的內容，也不讀其他遊戲資料；結果只取決於參數，所以只用 CH01 待命一張快照。

沒有緩衝區。參數是表的全部 215 個道具編號（0～0xD6），每個一個案例；本體沒有分支，只有一條路徑，全部涵蓋。原版的 23 個呼叫點傳的都是從道具格或商店清單取出、零擴展成 32 位元的 byte，例如 0x114B6 推入道具格 +1 的編號。其中 0x1E8A5、0x1E9BD、0x1ED6A、0x2A042 沒有檢查攻擊者是否裝備武器：沒有裝備時讀到的是道具欄前一個 byte（`runtime_char` 的 +9，初始化時在 0x10F02、0x11349 寫成 0），等於傳 0，也在案例之內。另外，`fd2_compute_equipped_stats_with_item_preview` 在 0x2F043 對 8 個道具格逐格呼叫，之後才在 0x2F04D 檢查裝備旗標，所以沒有道具的格存的編號也會傳入，例如入隊時寫入的 0xFF（0x1136F）。0xFF 超出表的範圍，沒有放進案例：函式不檢查範圍，執行的指令相同，而且空格的回傳位址不會被使用（0x2F050 跳過）。

回傳值是指標，以 `returns ... pointer` 比記號：兩邊都指向道具效果表的同一位移（道具 `item_id` 是 +23 × `item_id`）才算相等。

```funcio
snapshot idle 1
returns fd2_get_item_effect_entry pointer
case id0
call fd2_get_item_effect_entry 0
case id1
call fd2_get_item_effect_entry 1
case id2
call fd2_get_item_effect_entry 2
case id3
call fd2_get_item_effect_entry 3
case id4
call fd2_get_item_effect_entry 4
case id5
call fd2_get_item_effect_entry 5
case id6
call fd2_get_item_effect_entry 6
case id7
call fd2_get_item_effect_entry 7
case id8
call fd2_get_item_effect_entry 8
case id9
call fd2_get_item_effect_entry 9
case id10
call fd2_get_item_effect_entry 10
case id11
call fd2_get_item_effect_entry 11
case id12
call fd2_get_item_effect_entry 12
case id13
call fd2_get_item_effect_entry 13
case id14
call fd2_get_item_effect_entry 14
case id15
call fd2_get_item_effect_entry 15
case id16
call fd2_get_item_effect_entry 16
case id17
call fd2_get_item_effect_entry 17
case id18
call fd2_get_item_effect_entry 18
case id19
call fd2_get_item_effect_entry 19
case id20
call fd2_get_item_effect_entry 20
case id21
call fd2_get_item_effect_entry 21
case id22
call fd2_get_item_effect_entry 22
case id23
call fd2_get_item_effect_entry 23
case id24
call fd2_get_item_effect_entry 24
case id25
call fd2_get_item_effect_entry 25
case id26
call fd2_get_item_effect_entry 26
case id27
call fd2_get_item_effect_entry 27
case id28
call fd2_get_item_effect_entry 28
case id29
call fd2_get_item_effect_entry 29
case id30
call fd2_get_item_effect_entry 30
case id31
call fd2_get_item_effect_entry 31
case id32
call fd2_get_item_effect_entry 32
case id33
call fd2_get_item_effect_entry 33
case id34
call fd2_get_item_effect_entry 34
case id35
call fd2_get_item_effect_entry 35
case id36
call fd2_get_item_effect_entry 36
case id37
call fd2_get_item_effect_entry 37
case id38
call fd2_get_item_effect_entry 38
case id39
call fd2_get_item_effect_entry 39
case id40
call fd2_get_item_effect_entry 40
case id41
call fd2_get_item_effect_entry 41
case id42
call fd2_get_item_effect_entry 42
case id43
call fd2_get_item_effect_entry 43
case id44
call fd2_get_item_effect_entry 44
case id45
call fd2_get_item_effect_entry 45
case id46
call fd2_get_item_effect_entry 46
case id47
call fd2_get_item_effect_entry 47
case id48
call fd2_get_item_effect_entry 48
case id49
call fd2_get_item_effect_entry 49
case id50
call fd2_get_item_effect_entry 50
case id51
call fd2_get_item_effect_entry 51
case id52
call fd2_get_item_effect_entry 52
case id53
call fd2_get_item_effect_entry 53
case id54
call fd2_get_item_effect_entry 54
case id55
call fd2_get_item_effect_entry 55
case id56
call fd2_get_item_effect_entry 56
case id57
call fd2_get_item_effect_entry 57
case id58
call fd2_get_item_effect_entry 58
case id59
call fd2_get_item_effect_entry 59
case id60
call fd2_get_item_effect_entry 60
case id61
call fd2_get_item_effect_entry 61
case id62
call fd2_get_item_effect_entry 62
case id63
call fd2_get_item_effect_entry 63
case id64
call fd2_get_item_effect_entry 64
case id65
call fd2_get_item_effect_entry 65
case id66
call fd2_get_item_effect_entry 66
case id67
call fd2_get_item_effect_entry 67
case id68
call fd2_get_item_effect_entry 68
case id69
call fd2_get_item_effect_entry 69
case id70
call fd2_get_item_effect_entry 70
case id71
call fd2_get_item_effect_entry 71
case id72
call fd2_get_item_effect_entry 72
case id73
call fd2_get_item_effect_entry 73
case id74
call fd2_get_item_effect_entry 74
case id75
call fd2_get_item_effect_entry 75
case id76
call fd2_get_item_effect_entry 76
case id77
call fd2_get_item_effect_entry 77
case id78
call fd2_get_item_effect_entry 78
case id79
call fd2_get_item_effect_entry 79
case id80
call fd2_get_item_effect_entry 80
case id81
call fd2_get_item_effect_entry 81
case id82
call fd2_get_item_effect_entry 82
case id83
call fd2_get_item_effect_entry 83
case id84
call fd2_get_item_effect_entry 84
case id85
call fd2_get_item_effect_entry 85
case id86
call fd2_get_item_effect_entry 86
case id87
call fd2_get_item_effect_entry 87
case id88
call fd2_get_item_effect_entry 88
case id89
call fd2_get_item_effect_entry 89
case id90
call fd2_get_item_effect_entry 90
case id91
call fd2_get_item_effect_entry 91
case id92
call fd2_get_item_effect_entry 92
case id93
call fd2_get_item_effect_entry 93
case id94
call fd2_get_item_effect_entry 94
case id95
call fd2_get_item_effect_entry 95
case id96
call fd2_get_item_effect_entry 96
case id97
call fd2_get_item_effect_entry 97
case id98
call fd2_get_item_effect_entry 98
case id99
call fd2_get_item_effect_entry 99
case id100
call fd2_get_item_effect_entry 100
case id101
call fd2_get_item_effect_entry 101
case id102
call fd2_get_item_effect_entry 102
case id103
call fd2_get_item_effect_entry 103
case id104
call fd2_get_item_effect_entry 104
case id105
call fd2_get_item_effect_entry 105
case id106
call fd2_get_item_effect_entry 106
case id107
call fd2_get_item_effect_entry 107
case id108
call fd2_get_item_effect_entry 108
case id109
call fd2_get_item_effect_entry 109
case id110
call fd2_get_item_effect_entry 110
case id111
call fd2_get_item_effect_entry 111
case id112
call fd2_get_item_effect_entry 112
case id113
call fd2_get_item_effect_entry 113
case id114
call fd2_get_item_effect_entry 114
case id115
call fd2_get_item_effect_entry 115
case id116
call fd2_get_item_effect_entry 116
case id117
call fd2_get_item_effect_entry 117
case id118
call fd2_get_item_effect_entry 118
case id119
call fd2_get_item_effect_entry 119
case id120
call fd2_get_item_effect_entry 120
case id121
call fd2_get_item_effect_entry 121
case id122
call fd2_get_item_effect_entry 122
case id123
call fd2_get_item_effect_entry 123
case id124
call fd2_get_item_effect_entry 124
case id125
call fd2_get_item_effect_entry 125
case id126
call fd2_get_item_effect_entry 126
case id127
call fd2_get_item_effect_entry 127
case id128
call fd2_get_item_effect_entry 128
case id129
call fd2_get_item_effect_entry 129
case id130
call fd2_get_item_effect_entry 130
case id131
call fd2_get_item_effect_entry 131
case id132
call fd2_get_item_effect_entry 132
case id133
call fd2_get_item_effect_entry 133
case id134
call fd2_get_item_effect_entry 134
case id135
call fd2_get_item_effect_entry 135
case id136
call fd2_get_item_effect_entry 136
case id137
call fd2_get_item_effect_entry 137
case id138
call fd2_get_item_effect_entry 138
case id139
call fd2_get_item_effect_entry 139
case id140
call fd2_get_item_effect_entry 140
case id141
call fd2_get_item_effect_entry 141
case id142
call fd2_get_item_effect_entry 142
case id143
call fd2_get_item_effect_entry 143
case id144
call fd2_get_item_effect_entry 144
case id145
call fd2_get_item_effect_entry 145
case id146
call fd2_get_item_effect_entry 146
case id147
call fd2_get_item_effect_entry 147
case id148
call fd2_get_item_effect_entry 148
case id149
call fd2_get_item_effect_entry 149
case id150
call fd2_get_item_effect_entry 150
case id151
call fd2_get_item_effect_entry 151
case id152
call fd2_get_item_effect_entry 152
case id153
call fd2_get_item_effect_entry 153
case id154
call fd2_get_item_effect_entry 154
case id155
call fd2_get_item_effect_entry 155
case id156
call fd2_get_item_effect_entry 156
case id157
call fd2_get_item_effect_entry 157
case id158
call fd2_get_item_effect_entry 158
case id159
call fd2_get_item_effect_entry 159
case id160
call fd2_get_item_effect_entry 160
case id161
call fd2_get_item_effect_entry 161
case id162
call fd2_get_item_effect_entry 162
case id163
call fd2_get_item_effect_entry 163
case id164
call fd2_get_item_effect_entry 164
case id165
call fd2_get_item_effect_entry 165
case id166
call fd2_get_item_effect_entry 166
case id167
call fd2_get_item_effect_entry 167
case id168
call fd2_get_item_effect_entry 168
case id169
call fd2_get_item_effect_entry 169
case id170
call fd2_get_item_effect_entry 170
case id171
call fd2_get_item_effect_entry 171
case id172
call fd2_get_item_effect_entry 172
case id173
call fd2_get_item_effect_entry 173
case id174
call fd2_get_item_effect_entry 174
case id175
call fd2_get_item_effect_entry 175
case id176
call fd2_get_item_effect_entry 176
case id177
call fd2_get_item_effect_entry 177
case id178
call fd2_get_item_effect_entry 178
case id179
call fd2_get_item_effect_entry 179
case id180
call fd2_get_item_effect_entry 180
case id181
call fd2_get_item_effect_entry 181
case id182
call fd2_get_item_effect_entry 182
case id183
call fd2_get_item_effect_entry 183
case id184
call fd2_get_item_effect_entry 184
case id185
call fd2_get_item_effect_entry 185
case id186
call fd2_get_item_effect_entry 186
case id187
call fd2_get_item_effect_entry 187
case id188
call fd2_get_item_effect_entry 188
case id189
call fd2_get_item_effect_entry 189
case id190
call fd2_get_item_effect_entry 190
case id191
call fd2_get_item_effect_entry 191
case id192
call fd2_get_item_effect_entry 192
case id193
call fd2_get_item_effect_entry 193
case id194
call fd2_get_item_effect_entry 194
case id195
call fd2_get_item_effect_entry 195
case id196
call fd2_get_item_effect_entry 196
case id197
call fd2_get_item_effect_entry 197
case id198
call fd2_get_item_effect_entry 198
case id199
call fd2_get_item_effect_entry 199
case id200
call fd2_get_item_effect_entry 200
case id201
call fd2_get_item_effect_entry 201
case id202
call fd2_get_item_effect_entry 202
case id203
call fd2_get_item_effect_entry 203
case id204
call fd2_get_item_effect_entry 204
case id205
call fd2_get_item_effect_entry 205
case id206
call fd2_get_item_effect_entry 206
case id207
call fd2_get_item_effect_entry 207
case id208
call fd2_get_item_effect_entry 208
case id209
call fd2_get_item_effect_entry 209
case id210
call fd2_get_item_effect_entry 210
case id211
call fd2_get_item_effect_entry 211
case id212
call fd2_get_item_effect_entry 212
case id213
call fd2_get_item_effect_entry 213
case id214
call fd2_get_item_effect_entry 214
```
