# Task index — progress SSOT

Read this file first after a new conversation, compaction, or terminal restart.

## 接手

- **工程任務**　[16｜雙探頭工作站](16_lab-station.md#hand-off)。正式列印來源由[模型清單](../../models/lab-station/model-spec.json)選定，[操作與列印](16_lab-station.md#ec78-r4-操作與列印)提供入口。
- **目前候選**　[DST r12](../verification/lab-station/24-dst-end-audit.md)有單件與首格冷工具的數位靜態證據。整機熱裝反例仍失敗，裸件預埋列為工法方向。溫度端、共用件及先前候選的收據見任務交接。
- **下一步**　[goot M3 三孔行程與可操作原生檔](../verification/lab-station/26-m3-hot-tool-stroke.md)已完成裸件直線進退及指定握姿的數位檢查。依[實物試片驗證單](../verification/lab-station/27-m3-coupon-test.md)安排材料試片確認齊平熱印、退出帶起與冷卻後抗拔。三孔已開檔的獨立 GUI 試用辨識 9/9 個姿態，錯選後 3 步復原，最後停在 A41。
- **雙腕分析**　[首格單位載荷基準](../verification/lab-station/wrist-fea/README.md)提供 DST-044、TRI-036 的夾持圖、位移、應力取樣及網格細化證據。[第 1 格載荷表](../verification/lab-station/wrist-fea/load-arms.csv)列出 41 個位置的實機右手力臂及[兩端卡匣的首格扭矩區間](../verification/lab-station/wrist-fea/README.md#卡匣重量對齒座的扭矩)。[齒座滑移觀測基準](../../models/ec78-r7-component-index/contact-review/stress-plan.md#齒座開始滑移的觀測基準)已用正反半齒錯相驗證。[雙腕 M5 試裝五金](../../models/ec78-r7-component-index/contact-review/README.md#雙腕試裝五金)已核對 28 mm 頭下長與 20 mm 太短的反例。[退齒控制鍵與鎖件](../../models/ec78-r7-component-index/contact-review/README.md#退齒後螺栓能否留在螺帽內)對回 2 mm 指令，28 mm 栓名目留入 2.70 mm，25 mm 栓會脫離。實機承載依 U05／U06 收斂外力、材料及試驗條件。
- **並行設計輸入與驗收**　按[未知責任表](../verification/lab-station/21-unknowns-and-owners.md)收斂 U01–U06／U14 的容器、探頭、LCD、材料與載荷，安排 U18 實體測試。實印、免修裝配、保持力及載重仍待驗。
- **共用工作流**　EC78 與 Web Inspector 已完成[兩個 Lane A 流程試點](../engineering/pilots.md#採用判定)。新模型先走[共用建模流程](../engineering/model-building-workflow.md)。非 EC78 杯座[試點](../verification/model-workflow-pilot/results.md)已通過數位單件、靜態審查與[無作者救援的 GUI 試用](../verification/model-workflow-pilot/gui-trial.md)，實物配合與承載待驗。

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
