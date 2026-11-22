# 業界方法與標準適用性

> 主責：外部依據、適用邊界與查閱層級。建立設計基準或專案審查時讀。下一步：[專案層級審查](project-review.md)。查閱日期：2026-11-22。

下表是方法選用登錄，**不是合規或認證聲明**。ISO目錄／摘要查閱不等於全文逐條審核；沒有讀到的條款不轉述成強制要求。全文條款、法規適用性或第三方認證未完成時，不能用「符合業界標準」概括交付。標準修訂須重新查官方狀態及影響。

| ID／一手來源與版本 | 本專案採用的用途 | 查閱層級／邊界 |
|---|---|---|
| IB-01 [NASA SE Handbook：系統工程](https://www.nasa.gov/reference/2-0-fundamentals-of-systems-engineering/)與[產品驗證](https://www.nasa.gov/reference/5-3-product-verification/) | 把使用情境、需求、介面、基準、技術審查、驗證與使用驗收接成生命週期；用於全專案，不只模型 | 官方公開章節。借用系統工程方法，不宣稱NASA專案資格 |
| IB-02 [ISO 10007:2017](https://www.iso.org/standard/70400.html)／[TC176公開說明](https://committee.iso.org/sites/tc176/home/projects/published/iso-10007-2017.html) | 組態識別、變更控制、狀態記錄與組態稽核：模型、配方、BOM、來源與證據必須是一組 | 目錄／摘要／官方說明；目錄列修訂中，沒有把工作草案當已發布新版；未做全文條款稽核 |
| IB-03 [ISO/ASTM 52910:2018](https://www.iso.org/standard/67289.html) | 在設計階段考慮AM能力與限制，連結材料、方向、支撐、裝配和功能 | 目錄／摘要；標準本身不供所有製程／材料的具體設計數值，不能從標準名推出通用壁厚 |
| IB-04 [ISO/ASTM 52920:2023](https://www.iso.org/standard/76911.html) | 製造計畫需記設備、流程、品質特徵與資格證據，分開CAD、切片、製程與成品驗收 | 目錄／摘要；對象是工業AM製造流程／場域。本專案比例採用方法，不宣稱創客設備已取得場域認證 |
| IB-05 [ISO 1101:2017](https://www.iso.org/standard/66777.html) | 配對基準、孔軸、位置／方向／形狀控制須能明確表達；公差來源由任務規格和製程能力決定 | 目錄／摘要，非全文GPS審核；不套用單一「全機±某值」來取代配合與公差鏈 |
| IB-06 [ISO 12100:2010](https://www.iso.org/standard/51528.html) | 以全生命週期辨識失效／危害、評估與降低風險：裝配、使用、維修、熱裝、玻璃和液體都要有情境 | 目錄／摘要。採風險方法；產品法規與電氣適用性須依產品用途另評，沒有判本機已符合機械安全標準 |
| IB-07 [AIAG APQP 3rd／Control Plan 1st](https://www.aiag.org/docs/default-source/quality-/apqp_cp-faqs.pdf)與[官方方法頁](https://go.aiag.org/apqp-cp)（2024） | 先規劃品質、風險、階段交付和控制計畫，再實作及確認；DQA在本案指設計品質保證工作 | 官方FAQ／介紹；不是汽車客戶PPAP或IATF驗收。DQA不是此處另有一張通用認證 |
| IB-08 [ISO 9241-210:2019](https://www.iso.org/standard/77520.html) | Web Inspector、交付入口與可理解操作依使用情境審查；辨識與操作成本歸Lane A | 目錄／摘要；該版官方列2025確認。操作量尺需本案先定，不把認知負荷簡化成任意選單數 |
| IB-09 [NIST AI 600-1（2024）](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | 評估LLM虛構、引用錯誤、過度推廣與人機配置；盲測、反例、限制及版本變更後重校準 | 公開原文的confabulation、MEASURE 2.5等相關段落。兩輪同模型判讀不等於兩種獨立量測核心 |
| IB-10 [MCP Tools規格2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) | 工具可發現、schema、結構化結果、圖片與錯誤語意；工具宣告與真實行為分開驗 | 官方公開原文。版本對照用於規劃；未重跑initialize協商，不能稱已部署該版；annotations本身不提供狀態隔離 |

## 與技能及工程指南的關係

- SDD／IDD／BDD／TDD／DDD／SOLID是開發方法，分別對應規格、介面、情境、反例先行及分層；MDR負責資料定義到畫面的契約。它們不替代機械或製程證據。
- 埋母供應商及FDM廠商指南提供指定料件／工法的細節，例見[鎖點審查](model-rubric.md#塑膠鎖點埋母與工具)。它們屬設計輸入，不能代替IB-01到IB-10的專案審查。
- 新增模組前依[工具與重用](tool-routing.md)查repo／GitHub，記版本、授權、維護、介面與導入成本；可重用的流程與幾何分別判斷。引用了專案名稱不算完成重用評估。
- 需要精確條款合規時，先取得對應正式版本與適用條文，建立逐條證據矩陣再判定。現階段先執行下頁的可觀察專案規則。
