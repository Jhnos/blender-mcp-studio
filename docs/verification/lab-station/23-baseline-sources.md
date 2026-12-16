# 設計基準來源帳 SRC v0.1

> 主責：W1主張的來源、查閱行／頁及適用邊界。2026-11-22。回[整機設計基準](18-system-design-basis.md)。下列S-ID供18–22頁縮寫引用，指向此處的原文位置，不把二手推論當實測。

## 本地一手記載與既有收據

| SRC | 原文位置／查閱範圍 | 可支援及不可支援的主張 |
|---|---|---|
| S01 | [讀檔:任務16](../../tasks/16_lab-station.md#specification) L9–39；[歷史交接的板材方案段](../../archive/2026-11-24-task-16-handoff-record.md#verified-facts)；原對話關於塑膠、板材、少冗餘、熱埋母與本輪文件優先的指示 | 使用者既有要求及工程範圍；約200mm、250mL、8共用連桿、PLA/0.4/0.2及免鑽磨已知。歷史候選3mm／8角件不是現版全機BOM或必須八角件 |
| S02 | [讀檔:ModelSpec](../../../models/lab-station/model-spec.json) L4–17；[r4 README](../../../models/lab-station-ec78-r4/README.md) L3–5 | 正式r4／78 STL／3MF身份、初始列印設定；mechanism.suites空陣列不等於機構通過或不存在歷史試驗。正式README亦明示實印配合、鎖緊與承載待驗 |
| S03 | [讀檔:scope](01-scope.md) L7–29；[研究矩陣](07-matrix.md) L3–7；[C需求](14-current-delivery-contract.md) L3–32 | 區分歷史V3／研究幾何與目前交付；OD70/ID66、Z110、直上100、長溫度桿是歷史條件。C05/C08/C12/C13的未知不可用歷史假設默認 |
| S04 | [讀檔:外購基準](16-probe-hardware-basis.md) L7–22 | 使用者探頭種類、指定原廠款與實物未知；不是探頭完整BOM或現場量測 |
| S05 | [讀檔:r9原生重讀](../../../tmp/EC78-r9-temperature-service/native-reopen.json) L2–18及mesh_objects_verified；[規格](../../../tmp/EC78-r9-temperature-service/spec.md) L7–14；[獨立終答](../../../tmp/EC78-r9-temperature-service/independent-final-review.md)「最終限定結論」；[尺寸](../../../tmp/EC78-r9-temperature-service/measurements.json)root/index欄；[r8規格](../../../tmp/EC78-r8-probe-rebuild/spec.md)R-D1/R-C1 | 讀到既有數位收據，不宣稱本輪重測。r9 SHA、192角色、工作視窗前輪r7、工具／頭／滑孔名目值與服務限制可追溯；不能推物理／全機資格。tmp為可查的候選工程證據，不是正式研究數據庫或乾淨checkout保證 |
| S10 | [讀檔:Lane A](../../engineering/lane-a.md) L5–19；[專案規則](../../engineering/project-review.md)「專案量尺」；[模型分級](../../engineering/model-maturity.md)層0–6 | 專案規則及進階方法，不是執行成功。覆蓋／獨立／未知與物理責任有明確界線 |

行號是查閱時位置，段落／ID為長期導航。核對來源變更時以檔案SHA及語意內容為準，不能只沿舊行號。檔案指紋保存於本輪來源快照，任務交接提供入口。

## 本輪親查的原廠資料

| SRC／官方原始來源 | 實際查到的位置與資料 | 本輪採用邊界 |
|---|---|---|
| S06 [DFRobot DFR0198 Wiki](https://wiki.dfrobot.com/dfr0198) | Specification L57–59：不鏽鋼頭Ø6×35mm、線Ø4、90cm；介紹L27另分線材溫度建議與感測範圍 | 是SKU DFR0198，不是所有DS18B20封裝，也未確認使用者持有此款；線長不是裁線規格、不決定整機工作溫度 |
| S07 [HINOTEK E201-BNC](https://www.hinotek.com/?product=e-series-laboratory-ph-electrode) | Specifications L49–55：該型號、Epoxy外殼、120×12mm | 使用者僅稱E201系列，尾碼仍未知；本輪沒有用相似BNC款替代C款實物 |
| S08 [Bambu官方P2S介紹](https://blog.bambulab.com/the-icon-redefined-meet-the-p2s-a-completely-reengineered-version-of-the-ultra-productive-p1-series/)的Specs段／[官方P2S使用手冊](https://csm.bblcdn.com/hub/9425242c00344b0e801b6179f9a243aa.pdf) | 官方介紹L99–102列build volume256×256×256mm；手冊V1.0 2026.05可讀，但本輪文字擷取未命中256，不用該空結果否定規格 | 只用名目設備包絡作設計輸入。實際噴嘴／盤型／切片禁區／設定與當前機器未檢，不擅自認定全體積可用 |
| S09 [Bambu PLA Basic TDS V3.0](https://store.bblcdn.eu/s8/default/073e722a4aa44f7cbfdc419d597475cc/Bambu_PLA_Basic_Technical_Data_Sheet.pdf) | p2物性／機械數據、p4試片／退火乾燥、p5適用聲明；web原文L45–46、79–100 | 指定牌號的參考資料，不是已選材料或本機可用應力。試片條件與機件不等，不回填通用PLA常數或溫度限值 |
| S11 [Waveshare原文件](https://docs.waveshare.com/ESP32-S3-Touch-LCD-5)及[原尺寸圖](https://docs.waveshare.com/assets/images/ESP32-S3-Touch-LCD-5-touch-size-2-f55a9abf7b42455adbc880b71b4b92f9.webp) | [讀檔:10-model](10-model.md) L23、124、137–139已記玻璃及原URL；官方頁L157–180列同系列4款／SKU，L387–395分觸控／非觸控尺寸圖 | 已視讀觸控版原圖與[原廠較高解析度圖](https://www.waveshare.com/img/devkit/ESP32-S3-Touch-LCD-5/ESP32-S3-Touch-LCD-5-details-size-2.jpg)。背面絲印 Rev 1.2，圖示尺寸詳下。實際 SKU 與 PCB 版次待核 |

## 查詢的限制與下一步

- Bambu技術規格兩個URL本輪web取用回402；可能是存取／付費／中介限制，不能據此推定產品無規格或設備不可用。已改由可讀的官方產品介紹核對名目包絡。
- 試開DWK容器產品URL未能取得可讀內容，原因可為路徑／站點／工具存取限制；未用轉售頁尺寸填實物杯。U01仍先找實際杯身份，再對應原廠圖。
- S11 原圖重取成功。正面玻璃 127.70 ±0.10 × 87.45 ±0.10 mm，四角 R4，可視區 109.00 ±0.20 × 65.80 ±0.20 mm。背面 PCB 120.50 × 75.50 mm，四角孔中心距 111.00 × 63.00 mm，圖註 4×M2.50；99.00 mm 引線指向另一對內側位置。圖上未給 M2.50 的鑽孔徑。側視總厚標 14.00 mm，未含配對插頭和線彎。
- [原廠系列比較](https://www.waveshare.com/esp32-s3-touch-lcd-5.htm)將 112.4 × 75.1 mm 列在 4.3B 標準版。I-09 可先採 S11 對照參考板。實裝資格仍需核對板背料號、版次、接頭方向和插接包絡。既有 10-model 的前框四孔供外殼互鎖，須另行辨認實機有無 PCB 支承。
- [官方資源頁](https://docs.waveshare.com/ESP32-S3-Touch-LCD-5/Resources-And-Documents)的[機構圖包](https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-5/ESP32-S3-Touch-LCD-5_Drawing.zip)含 PDF 及 Creo 匯出的 STEP 裝配。核讀 STEP 產品名包含 BOARD、50H-800480-TP、50H-800480-IPS，可供後續對位。未確認該 STEP 與在用板件版次相符。STEP SHA-256 為 `76926119d095e5d32a7efd339ba5251efceaca0c137ecd7f390acf5f79705c4c`。
- PDF 正視圖的可視區左及上緣均從玻璃外緣量 9.35 mm；可視區垂直方向偏心 1.475 mm，配合檢查要保留面板上下方向。[ModelSpec](../../../models/lab-station/model-spec.json) 選定的 r4 前框 STL 已逐檔計算雜湊，與 [r4 清單](../../../models/lab-station-ec78-r4/SHA256.json)及[窗孔量測收據](../../../models/lab-station-v91/驗證/lcd-fit.json)的 oracle_sha256 三者相同。對應的成品窗孔為 111.10 × 70.20 mm，在該收據的定位及公差假設下，最小可視區邊緣餘量約 0.325 mm。這項結論只涵蓋同位元組的前框。
- 圖檔 SHA-256，依原始下載位元組核對：文件站 WebP `8978d2eb61a16f034f95618fa245161227d159a0972d2900fdfaf6d570e26c4d`，產品站 JPG `074f42cc193ba6708f5bab1819e93a2189ea4c032cd7c3f435fabad39af7d9bd`。
- 本輪在以上具名來源未取得全機載荷、壽命、操作力、精度、環境／液體、材料與實物工具等設計輸入；這只描述已查範圍，完整流程責任各連U表，不宣稱所有地方皆不存在。
- 技能盤點沿blender-mcp-studio、academic-rigor、requirement-traceability、verification-plan-design及DCC規則。工具盤點有讀檔／shell／web，當前目錄未提供直接Blender MCP；本輪不需要連線或啟動任何Blender。沒有新增通用模組，不引入新引擎；將來W2/W3新增模組前仍依[重用規則](../../engineering/tool-routing.md)查repo／GitHub。
