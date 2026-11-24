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
| S11 [Waveshare原文件](https://docs.waveshare.com/ESP32-S3-Touch-LCD-5)及[原尺寸圖](https://docs.waveshare.com/assets/images/ESP32-S3-Touch-LCD-5-touch-size-2-f55a9abf7b42455adbc880b71b4b92f9.webp) | [讀檔:10-model](10-model.md) L23、124、137–139已記玻璃及原URL；官方頁L157–180列同系列4款／SKU，L387–395分觸控／非觸控尺寸圖 | 本輪找到原參考系列，仍不能認定使用者實際SKU／PCB版次。官方文字摘要112.4×75.1不是玻璃127.70×87.45的替代；本輪未視讀該原圖，web圖無文字、下載403，尺寸層級待核，不能選一組數字覆寫模型 |

## 查詢的限制與下一步

- Bambu技術規格兩個URL本輪web取用回402；可能是存取／付費／中介限制，不能據此推定產品無規格或設備不可用。已改由可讀的官方產品介紹核對名目包絡。
- 試開DWK容器產品URL未能取得可讀內容，原因可為路徑／站點／工具存取限制；未用轉售頁尺寸填實物杯。U01仍先找實際杯身份，再對應原廠圖。
- LCD原URL已從既有文件追回S11；圖像web未提供可讀文字、直接取圖回403，可由存取限制／授權／防護等造成，不能推定原圖不存在。玻璃數字保持原記載且不自動採網頁摘要新值，U14繼續核SKU／板版次及原圖；沒有改模型。
- 本輪在以上具名來源未取得全機載荷、壽命、操作力、精度、環境／液體、材料與實物工具等設計輸入；這只描述已查範圍，閉環責任各連U表，不宣稱所有地方皆不存在。
- 技能盤點沿blender-mcp-studio、academic-rigor、requirement-traceability、verification-plan-design及DCC規則。工具盤點有讀檔／shell／web，當前目錄未提供直接Blender MCP；本輪不需要連線或啟動任何Blender。沒有新增通用模組，不引入新引擎；將來W2/W3新增模組前仍依[重用規則](../../engineering/tool-routing.md)查repo／GitHub。
