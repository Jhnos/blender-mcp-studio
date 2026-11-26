# EC78 r7 整機組件查找

兩端腕件、C／D 銷、固定座及卡匣的[三版對照與 r4、r12 編號副本](cross-version/README.md)。

開啟 [編號整機](EC78-r7-整機組件編號.blend)，在右上物件清單的放大鏡輸入 **TRI-036** 或 **三探頭腕件**。選取結果，在 3D 視窗用「檢視 → 框選所選項目」看腕件。場景 01 保留整機，場景 02 保留腕部與連桿，兩者都是第 1 格。

| 找哪一件 | 位置號 | r7 幾何號 |
|---|---|---|
| 三探頭腕件 | EC78-TRI-036 | EC78-G104 |
| 三探頭 C 銷 | EC78-TRI-025 | EC78-G101 |
| 三探頭固定座 | EC78-TRI-044 | EC78-G111 |
| 毛細管腕件 | EC78-DST-044 | EC78-G076 |
| 兩臂共八支連桿 | 在清冊搜 EC78-G062 可列出八個安裝位置 | EC78-G062 |

[完整清冊](components.csv)包含 BOX 箱體及周邊 79 處、DST 毛細管機構 48 處、TRI 三探頭機構 46 處、RTE 線路與線槽 8 處。181 是模型位置數，包含參考件與量規。每個物件的自訂屬性保留位置號、中文名、幾何號、原角色和來源版。

**同一腕端位置的兩張圖怎麼讀**（EC78-TRI-036）

- 完整圓座對應 r7 靜態候選，場景 02、第 1 格。[整件背面](TRI-036-r7-frame1-rear.png)
- 舊腕件第三軸座有月牙形缺損。操作試用檔 `EC78-r4-wrist-fit-review.blend` 的場景 06、第 1962／2320 格，顯示 C 銷半剖。該舊幾何尚未登錄幾何號。[操作試用來源](../../docs/verification/whole-part-calibration/wrist-timed.json)

[原生重讀收據](verification.json)記錄來源與編號副本 SHA256。編號範圍是 r7；正式交付依 [ModelSpec](../lab-station/model-spec.json)，DST r12 另有[候選審查](../../docs/verification/lab-station/24-dst-end-audit.md)。[共用命名規則](../../docs/engineering/component-identification.md)
