# docs — 導航

Blender MCP Studio 的文件樹。**一檔一主題，互相 `[[wikilink]]` 指向。**
接手時不要全部讀完——照「何時該讀」欄位只載入你這一步需要的那幾個檔。

## 導航表

| 檔案 | 主題 | 何時該讀 |
|---|---|---|
| [[tasks/00_INDEX]] | 任務狀態（**進度唯一真相源**） | **每次接手的第一件事** |
| [[00-context]] | 專案目的、範圍、不在範圍 | 第一次接觸這個專案 |
| [[01-architecture]] | 核心不變式、分層、ADR、安全邊界 | 動任何 `src/`、`api/`、`web/src/` 之前 |
| [[10-runtime-ssot]] | **埠、路由、canonical URL、環境變數** | 需要任何埠號或位址時（別處都不寫這些） |
| [[11-mcp-clients]] | MCP 連線契約、二十二項工具、各 host 設定 | 接 MCP client 或改工具目錄 |
| [[12-deployment]] | LaunchAgent 部署、identity、prefix 契約 | 部署或改服務設定 |
| [[20-conventions]] | 程式碼風格、命名、DI、commit 慣例 | 寫 code 之前 |
| [[30-verification]] | **CI 分層、驗證指令、什麼不算證據** | 宣告「完成」之前 |
| [[LESSONS_LEARNED]] | 失效 class（新的在上） | **除錯動工前**，查同類教訓 |
| [[DEFERRALS]] | 刻意延後的抽象化 + 觸發條件 | 覺得「這裡明明可以再抽象」時 |
| [工程審查導航](engineering/README.md) | LLM 模型審查、技能盤點與 Lane A | 建模、開發、排查或準備交付時 |
| [所有模型的建立路徑](engineering/model-building-workflow.md) | 共用SKILL／MCP流程、用途分支及新任務範本 | 任何新建、匯入、拆建或實質修改模型的第一個建模入口 |
| [專案層級工程審查](engineering/project-review.md) · [業界依據](engineering/industry-basis.md) | 整機、SKILL／MCP、製程、風險與交付的整體判準 | 專案規劃、跨模組變更、重複退件及發布前 |
| [EC78整機設計基準](verification/lab-station/18-system-design-basis.md) | W1需求、介面、材料、未知責任與驗證門檻 | 改整機或模組前，先核對已定與未定輸入 |
| [[KNOWLEDGE]] | 知識放置規則與 5S 預算 | 要新增／搬移文件時 |
| [[hand-v3]] | 靈巧手 V3:單自由度線驅動 + 雙層充氣夾層 | 做 V3 的任何一片之前 |
| [[hand-framework]] | 靈巧手框架:連桿參數化,V3 與人手尺寸是兩個實例 | 改任何手的產生器、契約或包之前 |
| [[superpowers/specs/2026-10-21-mcp-complete-pipeline-design]] | 讓 MCP 完整：概念進、合規模型出的管線設計（草稿） | 規劃或實作任何新的 MCP 工具、port、驗證管線之前 |
| [[superpowers/specs/2026-10-22-printer-catalog-design]] | 印表機目錄：廠商解耦、不預設機器、可選印表機（Bambu／Creality） | 新增印表機、切片器或修改切片之前 |
| [[superpowers/specs/2026-11-10-geometry-engine-spike]] | 幾何引擎小試：solidcraft 與 build123d 各做 3 個零件，比較成功率、錯誤訊息與決定性 | 設計階段 1b 的 GeometryPort 或選幾何引擎之前 |

## 子目錄

| 目錄 | 內容 | 何時該讀 |
|---|---|---|
| `tasks/` | 進行中與待驗收的任務；`archive/` 放已驗收 | 每次接手 |
| `verification/` | 產出物 contract 流程與各版本視覺驗收 rubric | 產生或驗證機械模型時 |
| [工作站工程驗證手冊](verification/lab-station/15-engineering-playbook.md) | 工作站的原生、刀路與機構驗證程序 | 改工作站候選或驗實體接口時 |
| [EC78 組件拆建計畫](superpowers/plans/2026-11-12-ec78-repeatable-component-rebuild.md) | 重複件拆建範圍與驗收 | 接續 EC78 組件模組化時 |
| `archive/` | 已完成的 campaign 與被取代的文件 | **僅供追溯歷史，不得據以推斷現況** |

## 兩條硬規則

1. **進度只寫在 [[tasks/00_INDEX]]**。任何其他檔案都不記進度、狀態或完成度——
   同一件事寫兩處必然漂移。
2. **事實只寫在它的 SSOT 檔**。埠號與位址只在 [[10-runtime-ssot]]，驗證指令只在
   [[30-verification]]。其他地方要用就指過去。

這兩條由 `tests/unit/core/test_docs_dcc.py` 機器強制，不是靠自律。

## 接手 SOP

1. 讀 [[tasks/00_INDEX]] 找到 ACTIVE 或 AWAITING-ACCEPTANCE 的任務;`WAITING-ON-USER` 不是進行中。
   一個都沒有時就是沒有進行中的工作——索引頂端的「接手」段寫著在等誰;不要捏造任務。
2. 讀該任務檔的 hand-off 段，然後 `git log --oneline -5`。
3. 除錯前先查 [[LESSONS_LEARNED]] 有無同 class 教訓。
4. 依上表只載入這一步需要的檔；**不要重新掃描整個 repo** 去重建已完成的工作。

DST端修正前先讀[整件補審](verification/lab-station/24-dst-end-audit.md)。

受控建模MCP的非EC78試點：[規格與收據](verification/model-workflow-pilot/README.md)。
