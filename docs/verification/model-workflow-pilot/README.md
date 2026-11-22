# 非 EC78：受控建模 MCP 試點

> 主責：本輪需求、預定判準與證據入口。何時讀：驗證正式 MCP 的共用路徑。下一步：[工具契約](../../engineering/model-workflow-mcp.md)。來源與設計值唯一紀錄：[試跑輸入](trial-input.json)。

範圍只到數位單件和靜態配對。新建608尺寸檢視杯座；不使用EC78尺寸／材料／製程。既有Blender視窗、工作scene、frame、view及原物件保持原樣。不跑動作／切片；不把標稱配合當成實物或承載認證。

| 需求 | 預定驗證／失敗條件 |
| --- | --- |
| MW-01 LLM先查資料 | LLM實際查原廠名目尺寸、業界配合、GitHub授權和repo；不可把404或動態空頁當已讀。MCP查閱紀錄只是聲明，另由本輪查閱與判讀證據支持 |
| MW-02 缺資料不生成 | 正式MCP在research前build、缺width建基準皆拒絕；不呼叫Blender |
| MW-03 單件先於裝配 | 數值通過只到part_review；未看圖、來源SHA錯誤、未過單件取static皆拒絕；pending/fail不能進階 |
| MW-04 LLM判讀 | 主審及獨立上下文看同一批全件圖後，逐項給觀察、替代解釋、區辨檢查和結論。主審結論不提供給獨立初判 |
| MW-05 不打擾工作 | 同一PID；callback前後original_state相同，且window／view／frame的NativeSceneSession快照相同，保存再重讀native候選 |
| MW-06 可見可試 | 交付原生.blend及標籤截圖、實際審查結論；其數位靜態資格、未驗事項明示。任何必驗仍pending則不稱整案完成 |

數位名目：軸承8×22×7 mm；杯座外徑28.4、內腔22.4、高10、底3、中心孔9 mm。後三個杯座厚度／間隙為試點設計選值，中心孔為名目bore+1 mm，不是標準推薦尺寸。必看完整正反、四側與上下，單件查連通底／壁、開口功能、尖角與破損，靜態查底面就座、環向空隙、頂部開口及底孔對中。無拆卸工具／鎖點；不是運轉軸承座。

本輪狀態與收據另見 [results.md](results.md)；自動檢查綠燈不能替代該文件的LLM判讀。

同輪獨立答卷：[單件](independent-part.md) · [靜態配對](independent-static.md)。首次GUI開檔試用不在已驗結論內。
