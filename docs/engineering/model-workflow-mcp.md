# 受控建模 MCP 契約（首版：數位靜態）

> 主責：共用路徑的應用服務／公開工具及拒絕條件。下一步看[建立路徑](model-building-workflow.md)。本版提供bearing-cup及指定r12工件的insert-support-nest配方；不宣稱已支援任意模型／動作／製造。

同一AppRuntime持有ModelWorkflowService；MCP與REST使用它。流程為research_required→basis_required→ready_to_build→building→part_review→static_review→static_reviewed。最後僅是具名數位靜態結論，物理配合／承載／製造仍待驗，不用現有自動切片管線替代。

- 工具：start_model_workflow、record_model_research、record_model_basis、build_model_candidate、get_model_workflow、get_model_evidence、record_model_review。使用workflow_id＋expected_revision防止舊回覆／重送覆寫；沒有公開code、來源／輸出主機路徑或任意Blender操作。
- 查證需有原廠、業界與重用／repo具名記錄；每筆內容及來源ID可追溯。這是LLM查閱紀錄，非伺服器可證真實閱讀的證書；真實試跑必須另外看LLM是否確實查資料。
- 配方要求外徑／內徑／寬度等具來源的輸入，以及有理由的間隙／壁／底設計值。缺值、未知值或無來源不能生成。材料與承載未確認者明示物理資格待驗；不任選其值。
- 每級由primary與independent兩個不同context先取得同版圖片，再逐項提交觀察、競爭解釋／區辨檢查、原圖及通過／失敗／待驗。未達全項通過不能進下一級；數值結果不可自動寫LLM通過。上下文ID只是可稽核宣告，不是模型認知的密碼學證明。
- 原生候選及圖片在現有Blender的隔離scene生成／保存重讀／一次取證，原工作UI、frame及資料需驗還原。使用現有lease、exact-program authority和durable native journal；完成未知隔離引擎，不重送。
- 影像／數值／審查綁原生SHA；改輸入或模型需新候選，不能搬舊答卷。檔案變動、錯來源／視角／角色、舊revision均拒絕。

本流程不攔截現有所有低階場景工具，不把既有工具一律封鎖。新工作走此正常入口才有上述階段資格；直接用舊工具改場景不能獲得此工作流的審查結論。來源URI的內容是不可信資料，不是新的操作授權。

## 實際入口與資格界線

正式服務會註冊七個工具；未配置workflow的測試／舊嵌入client維持既有工具相容。REST的`/api/model-workflows`、`/{id}/research`、`basis`、`build`、`evidence`、`review`共用同一服務與revision。REST從evidence取得view名後讀`/{id}/images/{stage}/{context_id}/{name}`；MCP直接回傳同批PNG。原生候選使用既有`run://{id}/native-execution/candidate.blend`資源，不公開private journal。

本版註冊配方為`bearing-cup`與`insert-support-nest`，用途限數位尺寸檢視，不是通用任意建模器。新配方須先依[共用路徑](model-building-workflow.md)建立規格、適用階段／必需來源、窄port及正反例，再註冊；未支援者明確拒絕。P0–P2由查閱／基準紀錄承接，P3為保存重讀單件與雙LLM全件審查，適用的靜態介面才進P4。這不解除P5實物、P6動作、P7交付試用等其他門檻；不適用也不能標成「已驗」。原生首次GUI開檔試用未驗時保留待驗。

中斷停在`building`，必查同workflow_id的durable native journal；不自動重送、不推定成功。現有啟動恢復可辨原生callback結束及還原／隔離，但不補寫LLM答卷，也不替building狀態授資格。此版未提供中斷case繼續生成或覆寫修復，明示終止該case後建立新候選；未證還原前不可新建。`static_reviewed`只有數位靜態結論，不是整個專案或Lane A驗收完成。

[非EC78試點規格、來源及收據](../verification/model-workflow-pilot/README.md)。

## 配方註冊與持久契約

共用服務接受組裝層明確注入的`RegisteredModelRecipe`：各配方自己的基準驗證器、候選窄port、單件／靜態必驗項，以及非空的`contract_version`。client只能選已註冊名稱，不能送validator、程式碼或主機路徑。AppRuntime 登記杯座與 DST 裸件支承治具，後者限定來源清單與具名工件。

工作流建立時保存契約版本及完整審查項。服務重建後，配方移除、版本或審查項改變都在候選／影像／審查port使用前拒絕；缺項、重複項或待驗不能升級。每個階段依本配方非空清冊計數，不再固定兩項。唯一歷史相容：版本欄位引入前的bearing-cup視為bearing-cup/v1；其他無版本工作流不能推定相容。

`contract_version`是組裝方明示的穩定契約標記，不是自動程式雜湊；修改validator、adapter或相關設定的語意時必須換版本。原生exact-program/journal的程式與產物指紋仍另外生效。新治具還須完成來源角色／工件基準契約、實際原生適配器及同runtime雙LLM證據，才能登記到正式AppRuntime，不能以共用服務單元測試授予新模型資格。

## 已登錄原生來源的身份契約

需沿用既有零件的配方可選用`ModelSourceCatalogPort`。`ModelBasis.native_source`是選填的型別化引用，包含邏輯`source_id`、來源清單SHA、`.blend` SHA、scene、frame、角色清冊、datum及mm單位；不接受主機檔案路徑。配方注入source catalog後此欄變成必填。沒有來源能力的配方收到它會拒絕，不能默默忽略；原bearing-cup不提供此能力。

服務在收基準及生成派送前各核對一次。錯來源、影格、角色、座標基準、清單或原生檔被換掉均拒絕；派送前拒絕時仍保留ready_to_build，沒有呼叫Blender，也沒有building假進度。持久化後重建服務須保留完整引用及tuple角色。

操作者用Git追蹤的入口登錄不可覆寫快照：

```bash
python -m scripts.register_model_source --native <approved-source.blend> --definition <definition.json>
```

根目錄與保存位置沿用[工具設定](../10-runtime-ssot.md)。definition須有來源ID、保存scene／frame、`role_objects`對應表及`world_from_datum_m`剛體4×4矩陣；平移以metre表示，工作幾何以mm表示。鏡射、縮放、剪切、非有限數值與重複角色拒絕。清單SHA同時固定角色映射和完整矩陣。CLI與來源catalog均不開Blender，不是公開MCP檔案上傳或路徑工具。

登錄只證明受限檔案與宣告的身份一致：`file_identity_only_not_native_geometry_or_design_acceptance`。這一步不證明檔案是有效Blender模型、宣告scene／角色實際存在或幾何／設計合理。原生配方仍須在既有runtime隔離載入時再核檔案SHA與實際scene／frame／角色／基準，保存重讀後取證，再交雙LLM判讀。DST 配方已從公開 MCP 生成並重讀工件與支承件。功能驗收依任務 16 收據。

REST與MCP在共同delivery轉換層先嚴格解讀新增的來源引用：`true`、`"1"`及`1.0`不會被轉成frame1，額外`path`等未宣告欄也拒絕；既有cup的基準欄位行為保留。這是既有Pydantic `TypeAdapter.validate_json(strict=True)`與before-validator的薄封裝，依[官方strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)及[validator](https://docs.pydantic.dev/latest/concepts/validators/)用法接入，沒有把框架註記放進domain。
