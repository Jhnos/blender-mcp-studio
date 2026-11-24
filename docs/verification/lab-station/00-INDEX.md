# 工作站驗證計畫

進度唯一來源：[任務 16](../../tasks/16_lab-station.md)。此目錄定義驗證規格，不另維護進度。

| 文件 | 何時讀 |
|---|---|
| [01-scope](01-scope.md) | 改設計、宣告完成前 |
| [02-hypotheses](02-hypotheses.md) | 決定必須證明的行為 |
| [03-failure-modes](03-failure-modes.md) | 寫失敗案例前 |
| [04-scenarios](04-scenarios.md) | 執行操作驗證前 |
| [05-dummy-data](05-dummy-data.md) | 建立／清除模型前 |
| [06-scripts](06-scripts.md) | 重跑驗證 |
| [07-matrix](07-matrix.md) | 檢查 VOC 到產物的追溯 |
| [08-results](08-results.md) | 解讀結果與限制 |
| [09-references](09-references.md) | 選擇沿用的設計 |

使用者模型說明：[10-model](10-model.md)。

簡化基線：[12-simple-concept](12-simple-concept.md)。

電極臂延伸：[13-electrode-arm](13-electrode-arm.md)。

Claude存取v80交付件：[v80-claude-handoff](v80-claude-handoff.md)；管線輸入：[唯一版本宣告](../../../models/lab-station/model-spec.json)。

外購探頭、DS18B20封裝與暫用滴管建模前，讀 [外購件基準](16-probe-hardware-basis.md)。

[2026-11-22專案工程審查](17-project-engineering-audit.md)：產品／模型／製程／LLM／MCP差距快照與改善工作包；接續仍由任務索引管理。

## 整機設計輸入（W1）

| 文件 | 何時讀 |
|---|---|
| [18 整機設計基準](18-system-design-basis.md) | 先辨已定需求、原廠參考、候選名目及歷史假設 |
| [19 模組介面](19-module-interfaces.md) | 建／換／刪件，或查固定／負載／線路責任 |
| [20 材料製程](20-material-process-basis.md) | 選材料、公差、層向、板材、預埋或製造 |
| [21 未知責任](21-unknowns-and-owners.md) | 查缺什麼、工程由誰補、何時算關閉 |
| [22 驗證門檻](22-baseline-verification-plan.md) | 對回C需求、LLM觀察、測法及待凍結門檻 |
| [23 來源帳](23-baseline-sources.md) | 檢查尺寸／限制的原始出處與行／頁 |

[DST端整件補審及未通過項](24-dst-end-audit.md)：修DST腕件／快換／夾具前讀。

[DST熱埋治具設計輸入與配方契約](25-insert-fixture-basis.md)：處理裸件反力支承、定位、現成壓床重用與新增MCP配方前讀。
