# Task index — progress SSOT

Read this file first after a new conversation, compaction, or terminal restart.

## 接手

本專案目標包含未來各類模型的正確建立路徑。所有新建／匯入／拆建／改件先走[共用建模流程](../engineering/model-building-workflow.md)及用途分支，使用[新任務範本](../verification/model-template/README.md)；下列EC78為個案，尺寸／材料／機器／資格不自動沿用。共用流程已接AGENTS／SKILL與正式MCP，首個bearing-cup數位配方完成非EC78來源／基準／單件／靜態雙LLM試跑及拒絕反例，詳[收據與限制](../verification/model-workflow-pilot/results.md)。首次GUI開檔／無作者試用仍待驗，不稱完整Lane A；其他用途尚未校準。

目前工程任務是 [16｜雙探頭工作站](16_lab-station.md#hand-off)。接續先讀[整機設計基準DB v0.1](../verification/lab-station/18-system-design-basis.md)及[18項未知責任表](../verification/lab-station/21-unknowns-and-owners.md)，再按需讀介面／材料／驗證門檻；來源及原文行／頁集中在[來源帳](../verification/lab-station/23-baseline-sources.md)。15項設計輸入、10介面、7材料角色、13驗證計畫已對回C01–C13，但載荷、精度、實物幾何與材料性能未全凍結，沒有把計畫填成驗收成功。

DST最新工具／工法候選r12：[整件稽核與後續](../verification/lab-station/24-dst-end-audit.md)，入口 `tmp/EC78-r12-dst-fastener-access/README.md`，SHA `182c6ae56e138b410f689bc94e1d776fc18995f49e50a180368060c780a17165`。完整整機找到r11c兩內側工具碰HMI／下臂，實改兩夾緊點為外側+Y、卡匣背面埋母、夾蓋頭座加2mm；兩M3x20及一M3x25，三名目咬合3.7／外端餘量2mm。194產品與25工具原生讀回，188原角色local表面及8共母件保留。雙LLM共用32張初圖及補件，獨立核完EC線漏分類與20原面配對，有限通過單件及第1格冷工具名目靜態；三整機熱裝都失敗，只支持裸件先預埋幾何工法，實物治具／溫控／熱安全、強度／夾力、動作及首次GUI仍待驗，不稱整端／Lane A。單runtime原r7工作scene不變，未動作／切片；正式仍r4。

治具接續已完成r12保存件唯讀設計輸入：[三反力面／平托板反例與配方契約](../verification/lab-station/25-insert-fixture-basis.md)。卡匣兩反力面Y−0.4，燕尾最高Y5.2，名目避空高差5.6mm，平底托板方案被實材點拒絕；三面各432/432材料見證。已查repo／GitHub兩現成壓床及業界工法；正式MCP對未註冊治具配方實際拒絕，沒有workflow或生成。依新規則停在設計輸入／控制計畫，未建治具原生、未宣稱新治具LLM資格；下一步先接共用服務的具來源支承nest適配器及正反例，不走私有socket生成。產品最新版仍上列r12，正式r4不變，Blender未操作。 共用服務現已實作可注入／版本化配方綁定與逐配方必驗清冊，重建服務的換版／移除／改項、漏項／待驗及REST／MCP共用狀態已有26項聚焦測試；此為軟體擴充基礎，實際治具來源DTO／原生適配器尚未實作或上線，不能稱U-F05關閉。

r10沿用的溫度端來源為 `tmp/EC78-r9-temperature-service/README.md`。r9外側M3工具／手部在移杯前提下有完整整機靜態及獨立收據；裸件預埋不是整機熱裝資格。原卡扣、夾力、承載、實物尺寸與真正工具進退待驗。八支連桿共母件及原三座固定鏈保留，r5曾破壞共用件／姿態，不作接續來源。各版取捨及證據見任務交接，不重建歷史。

W1已完成可追溯的設計輸入整理，下一步由工程代理先沿U01–U06／U14收斂容器、探頭、LCD實物身份、基準、質量／載荷與材料，再定性能及ICD門檻；外購件先查既有資料及原廠，不能猜尺寸。U18負責安排實物測試資源，不將工程驗證轉交使用者。此輪文件／來源核對不代表物理驗收。該W1文件盤點輪未改模型或操作Blender；目前DST修訂依上列新候選範圍執行；正式ModelSpec仍r4。

- **工程驗收**　依 [Lane A](../engineering/lane-a.md) 執行。EC78 整件完整性辨識重新校準，先前局部試點及 Web Inspector 的證據依[修訂採用判定](../engineering/pilots.md#採用判定)保留各自範圍。
- **正式交付**　[共用模型宣告](../../models/lab-station/model-spec.json) 選用 EC78 r4。[操作與列印](16_lab-station.md#ec78-r4-操作與列印) 提供原生檔、78 件 STL 與 P2S 單盤。
- **工程候選**　HMI 前後殼鎖付、542 mm USB 低位路線及三片箱壁試片已有數位證據，候選尚未升格。主專案工程索引為 `tmp/EC78-維修姿態行程-6CDcEn99/README.md`，包含切片檔及可追溯的收據指紋。
- **組件拆建**　雙臂連桿、齒盤及其餘重複件的整機候選已完成。33 個具名角色與四線的 16,681 個樣本一致，取杯與 P2S 新切片通過。接續實體資格依[任務 16 交接](16_lab-station.md#hand-off)。
- **腕端拆建**　DST 與三探頭快換已有獨立母件及整機候選；腕端動作覆蓋須通過從正式原生階層獨立盤點的關卡。工程 README 的 78 件總表記錄 62 件拆建或原生表面對照收據，以及 16 件仍待正式配準的工程診斷。
- **待驗**　P2S 實印、免修整裝配、固定座抗拔、插頭殘留拉力與實際載重。箱壁試片的三件單盤已通過公開 MCP，估計 6.04 g PLA、21 分鐘。最近一次 30 秒 LAN 探索無公告，未啟動列印。
- **歷史查證**　只有追溯特定問題時，才讀[工程紀錄快照](../archive/2026-11-11-workstation-evidence-history.md)。

| State | Task | Priority |
|---|---|---|
| AWAITING-ACCEPTANCE | [`18_printer-catalog.md`](18_printer-catalog.md) | 印表機目錄：Bambu／Creality 解耦，不預設機器，可選印表機；P2S 用 Bambu Studio、六台 Creality 用 OrcaSlicer，每家一道真機閘門 |
| AWAITING-ACCEPTANCE | [`17_mcp-complete-pipeline.md`](17_mcp-complete-pipeline.md) | 讓 MCP 完整——階段 1：`ModelSpec` 進、可列印包與機器驗證證據出；第一實例為工作站目前交付件匯入路徑；設計與計畫在 `docs/superpowers/` |
| ACTIVE | [`16_lab-station.md`](16_lab-station.md) | 雙探頭量測工作站：250 mL 共杯、約 20 cm 伸距、P2S；獨立電極臂、齒槽與折平螢幕；全機工程資格待完成 |
| AWAITING-ACCEPTANCE | [`15_scene-list-and-chat-gate.md`](15_scene-list-and-chat-gate.md) | **場景清單不再只有十個**——上游 addon 截斷到 10;改由 adapter 有上界地讀,碰到上界會說。H6 綠了,對話路徑第一次有真機閘門;`--real` 32 條全綠 |
| TODO | [`14_hand-long.md`](14_hand-long.md) | **第五個實例:每指三關節**——`joint_count` 第一次建在 2 以外;主要風險是指掌比 |
| WAITING-ON-USER | [`07_hand-v3-coupon.md`](07_hand-v3-coupon.md) | **印一件指節、量七項公差**——幾何側全部完成且真機驗證通過,往下每一件事都要從這一件實體反推。**使用者執行** |
| AWAITING-ACCEPTANCE | [`06_hand-v3.md`](06_hand-v3.md) | 靈巧手 V3:文件樹 21 檔 + 追溯矩陣 22 條;域規格、手指、掌盤、整手、佈局全部做完,兩份真機契約 11/11 全綠,印製包已發布;**實體列印與台架量測未做** |
| AWAITING-ACCEPTANCE | [`05_octopus-hand-v2.md`](05_octopus-hand-v2.md) | 章魚手 V2:角點對齊手臂 + 加強莖 + 瞄準式抓取墊 + 每臂電線孔 + 全面倒角;兩份契約真機全綠,包已發布;實體列印未做,視覺 rubric 未判 |
| AWAITING-ACCEPTANCE | [`04_octopus-hand-v1.md`](04_octopus-hand-v1.md) | 五臂章魚手 V1：五邊形掌盤 + 五隻 V6 萬向臂，兩份契約真機全綠；實體列印未做 |
| AWAITING-ACCEPTANCE | [`03_knowledge-dcc-and-abstraction.md`](03_knowledge-dcc-and-abstraction.md) | docs DCC tree, duplication removed, anti-regeneration gates; `--real` tier green 2026-09-05; only the taste calls remain |
| AWAITING-ACCEPTANCE | [`02_tendon-universal-joint.md`](02_tendon-universal-joint.md) | V6 PIN models checksum-controlled under models/ (PR #4 merged 2026-09-05, `901cb53`); physical print coupon remains |

`WAITING-ON-USER` = 機器側已完成,下一步只有使用者能做(印、量、裁決);它不是 ACTIVE,checkpoint 不會把它當進行中。

[任務模板](templates/task_template.md) · [已驗收任務紀錄](../archive/2026-09-09-accepted-task-receipts.md)

Accepted tasks are moved to [`archive/`](archive/). Historical feature campaigns are under
[`../archive/`](../archive/) and are not active work.
