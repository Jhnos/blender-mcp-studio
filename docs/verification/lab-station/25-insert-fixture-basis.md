# DST埋母治具：設計輸入與受控配方契約 v0.1

> 主責：從r12工具審查延伸的裸件預埋支承；2026-11-23設計輸入。下一步依[受控MCP契約](../../engineering/model-workflow-mcp.md)註冊適配器，進[分級審查](../../engineering/model-maturity.md)。本文件不授予新模型、熱裝或實物資格。進度只在[任務索引](../../tasks/00_INDEX.md)。

## 來源、範圍與目的

VOC：延續DST三M3熱熔埋母的安裝進路、螺長、工具與整機干涉審查；r12只支持裸件預埋幾何入口，需把工件支承及定位納入工法。沿用既有Blender、不切工作scene、不另開窗；仍未授權動作或切片。

模型用途分支：功能／機構工具，先做數位尺寸與靜態支承候選，之後另驗實物熱裝。現有產品不修改。最新產品來源與SHA、三反力環面、432/432各面材料見證、平托板失敗點及MCP拒絕收據集中[設計輸入包](../../../tmp/EC78-dst-insert-fixture-basis/README.md)。主模型版本仍r12候選；正式ModelSpec仍r4。

## 工程基準與方案

| ID | 來源／量測或設計選擇 | 推論及限制 |
|---|---|---|
| B01 | 原socket C座標，r12保存件frame1，clamp反力面Y=-0.4、中心X=-30.5/-9.5、Z=-20 | 兩中心距21mm。反力應靠孔周材料，不能拿玻璃槽或燕尾當承壓支點 |
| B02 | 卡匣Y最高約5.2，比反力面高5.6mm | 整片平托板必碰燕尾。須分區支承與避空；5.6僅名目高差，不含裝夾／加工公差 |
| B03 | 固定座反力面中心(5,14,-17)，r2.31/3.5/4.8材料見證全在實體內 | 可研究獨立反力墊；不以齒尖承壓。見證半徑不等於已決治具尺寸 |
| B04 | 三M3x5.7、pilotØ4×6.7及r12熱工具參考包絡 | 僅沿用同候選基準；真實壓床／熱頭／材料未決，不能放行實際熱裝 |
| B05 | [SPIROL指南](https://uk.spirol.com/assets/files/ins-threaded-inserts-design-guide-uk.pdf)，PDF第17頁 | 熱裝定位孔於熱頭下、導引頭及正向止擋方法；不是FDM熱參數表，也不是整機熱安全證書 |

方案判斷：平板直接頂背面已由實材點負例拒絕。優先研究可更換工件nest＋孔背反力環墊＋不壓薄耳／槽的防轉定位，接現成壓床，不另造升降／熱控制主機。卡匣與固定座可共用底座接口、使用不同nest，互換性須由後續圖面及正反例證明，尚未確認共用成功。

## Prior art與重用判斷

查詢包含`site.github.com heat set insert press fixture Stealth Press`、`site.github.com "StealthPress"`、`site.github.com "heat-set" "press" "LICENSE"`，並以已找到的Barbatronic作查詢正對照。repo沿用model_workflow、NativeSceneSession、既有source/journal與r12量測，不創平行服務。

| 候選 | 版本／授權與能力 | 取捨 |
|---|---|---|
| [Barbatronic/Heat-Set-Insert-Press](https://github.com/Barbatronic/Heat-Set-Insert-Press) | commit3f757ab92c4e806abf130c67aaa181dd2170cf7a；MIT；FreeCAD原生、列印／雷切及BOM | 作外購／現成主機候選參考；沒有r12 nest介面，不能整包稱已適配。未複製檔案／程式 |
| [HexLions/Threaded-Insert-Press-Open-source](https://github.com/HexLions/Threaded-Insert-Press-Open-source) | commit9f30ab47b06560fbfb5c6b345d860ab53e83563f；詳細BOM與STL；已讀LICENSE為CC BY-SA 4.0（GitHub自動識別NOASSERTION） | 只參考主機分工；未取CAD／code。實際抽取前須保留署名與同授權影響，未證本件相容或實際精度 |
| SPIROL工業設備／指南 | 可換fixture與壓頭／止擋概念 | 採定位與流程控制方法，不引進整機控制系統、不宣稱此創客系統等同其資格 |

## 未知項與工程責任

| ID | 未決輸入 | 關閉方式與責任 | 阻擋項 |
|---|---|---|---|
| U-F01 | 實際壓床平台固定介面、行程與垂直度 | 工程代理先查可用設備／原廠圖；設備實際量測由專案安排 | 基座孔位、工具完整包絡與壓床適配 |
| U-F02 | 真實熱頭／烙鐵尺寸與溫控能力 | 工程代理取得料號及原廠圖；不能把r9參考包絡當實物 | 熱頭接口、熱安全與行程止擋 |
| U-F03 | 產品塑膠／列印製程、治具材料與熱暴露 | 工程代理對回材料BOM，先做有版本的試片與時間／溫度／壓力計畫 | 實際熱裝、剛性、熱變形與抗拔；不從EC78名稱猜PLA |
| U-F04 | 防轉定位、夾緊與反力墊幾何 | 模型工程代理按本案承托面與避空來源建候選，雙LLM先整件再配對 | 新治具數位靜態審查；材料未知可保留概念用途，不放行承載 |
| U-F05 | 正式MCP新配方未註冊 | 軟體工程代理按下列契約／反例接共用服務，真MCP實跑 | 新治具原生生成及工作流資格 |

未要求使用者自行解決工程驗證；現有資料不足者明列責任，不填猜測。

## MCP適配契約：先規格，再實作

候選名`insert-support-nest`，不是已註冊能力。必須延伸共用ModelWorkflowService／窄port及既有NativeRunner/journal，REST與MCP同服務；不要新增公開execute_code、任意程式碼、任意主機路徑入口。

輸入須能表達：用途／目標層級、來源artifact邏輯ID及SHA、source角色清冊、mm與局部座標、反力面／安裝軸／禁壓區／避空區、工具參考的具名來源與資格、材料／製程未知、設計選擇及理由。不能把新治具數字塞進bearing-cup欄位；既有杯座DTO與配方行為保持相容。來源解析與檔案授權留adapter，不進domain。

輸出：排他候選及SHA、產品／治具／診斷角色分類、原生保存重讀、同runtime原態收據、全件視角與支承剖面、接觸／避空量測，交給LLM判讀；不自動寫視覺通過。來源未凍結、角色或SHA錯、前置待驗、未知完成／還原未證明均拒絕生成或升級。

正式FQDN上的`start_model_workflow`對未註冊`dst-insert-support`已實際回覆`unsupported registered recipe; no generic code entry`，沒有workflow ID／生成，見輸入包。此為能力邊界反例，不能以私有socket改模繞過。

## 驗證控制計畫

| ID／需求 | 方法與判準 | 正反例／證據 | 工程界線 |
|---|---|---|---|
| V01 可承托並避開燕尾 | LLM整件指出反力面／孔／薄處；實際接觸區與不干涉、不能只查單殼 | 正：三432材料見證；負：平背板佔用實材點(5,3,-15)，已拒絕 | 現有原件量測，未建治具，不能當治具穩定通過 |
| V02 定位且不錯裝 | 先定基準及受力路徑，驗正裝、翻轉、偏一孔距與錯nest | 新模型同批原圖、接點剖面、定位反例；未執行 | 不靠LLM猜定位摩擦力 |
| V03 熱工具／手部空間 | 保留熱頭、柄、手與裸件／治具，明列安裝／冷卻狀態；不壓玻璃槽 | 工具就座／完整軸保留、錯高度、未卸玻璃負例；未執行 | 不放行整機熱裝；熱安全另驗 |
| V04 同源與前置 | 公開MCP從研究→基準→單件→靜態；每級雙LLM先圖後量測，缺資料不能跳級 | 未註冊反例已拒；新適配器真服務正例及錯來源／未通過前置待執行 | 目前只有能力邊界，不稱新配方已實作 |
| V05 交付可用 | 指定scene／frame／選件／定位／預期，未讀實作驗證者走通，不需作者救援 | 原生首次開檔與無指引試用待新候選後執行 | 看不到／看不懂／無法測試不算完成 |
| V06 熱裝製程 | 試片先校溫、時間、壓入與冷卻，量齊平、偏斜、拉拔／扭矩 | 真正材料、設備、樣本與限值須另凍結；未執行 | 不將有限數位接觸外推實物強度 |

Lane A分母包含本輪所選分支的必驗項，pending不剔除；目前不可寫100%治具驗收。只有設計輸入量測與未註冊拒絕有收據，沒有新模型、獨立治具目視或實物資格。

## 來源身份與軟體重用決策

治具適配器的原生來源引用依[共用身份契約](../../engineering/model-workflow-mcp.md#已登錄原生來源的身份契約)：r12來源邏輯ID為`ec78-r12-dst-static-v1`，角色`cartridge`／`fixed-socket`各對應`R12__V87_cap_cartridge`／`R12__V87_cap_fixed_socket`；datum為`original-socket-C`、保存scene為`01 r12完整整機｜第1格`、frame1。宣告矩陣從同版saved-surfaces的腕件W與design.json的socket_to_wrist L換算W×L取得；L平移先由mm轉m。身份登錄不代替原生重讀確認。

軟體重用查詢：`site.github.com python content addressed artifact storage sha256 manifest`及`site.github.com heat set insert support fixture press FreeCAD`。比對[content-addressed-store](https://github.com/Akhenaten-Sama/content-addressed-store)、[artifact-seal](https://github.com/ranaaryandev/artifact-seal)、[FreeCAD Fasteners](https://github.com/shaise/FreeCAD_FastenersWB)與[Adafruit熱熔壓床範例](https://github.com/adafruit/Adafruit_Learning_System_Guides/tree/master/Heat_Insert_Press)。前兩者是額外儲存／清單套件，後兩者涵蓋另一CAD工作台或壓床主機，均不是共用Blender runtime的來源窄介面；本輪不取code／CAD、不引新依賴，其版本與授權未完成採用審核，不能轉作可複製依賴。採用既有repo `native_source`的受限路徑／SHA讀取、現有journal與Python標準庫，新增的catalog只負責身份快照，沒有第二套Blender執行器。

來源登錄、正反例與獨立程式審查見[身份防線收據](../../../tmp/insert-support-source-workflow/README.md)。這是軟體身份證據；新治具原生生成、視覺審查及實物支承資格仍依本文件V01–V06逐項驗證，不能拿身份測試數目填作模型驗收分子。

## 定位治具的實際驗證與重跑

以上 v0.1 表格保留設計時點。後續從公開 MCP 取得定位版卡匣與固定座。各有四個一體擋面。獨立 LLM 檢視同批單件與靜態八視圖，確認環墊、厚壁定位與下方避空。三個 r12 熱工具與手部參考包絡對治具的交集均為零。熱頭或入口參考包絡對工件約有 0.000012–0.000020 mm³ 微量交集，均位於入口面，軸向厚度 0.0000098–0.0000119 mm。實物熱裝、施力及首次 GUI 試用待驗。[候選與操作說明](../../../tmp/EC78-DST-r12-定位治具/README.md)

初版卡匣在正裝上方 0.02 mm 與擋面交疊 12.65 mm³，即使環面與擋面的材料取樣都通過。修正版把擋面移到工件外側厚壁。配方 v4 在保存重讀之後檢查十一個靜態姿態。四個正裝高度需要零交集，四向偏移、兩向偏轉與反裝需要正交集。這組姿態與模型拓樸的單元反例可在未啟動 Blender 的 checkout 重跑。

```bash
python -m pytest tests/unit/core/test_insert_support_mesh.py -q --no-cov
python -m scripts.verify.insert_support_static <同一輪的native-execution目錄>
```

從登錄來源生成時，用 [工件來源宣告](../../../scripts/verify/contracts/insert-support/r12-source-definition.json) 比對 r12 候選。依[來源登錄與共用入口](../../engineering/model-workflow-mcp.md)登錄一次。用 `scripts/verify/model_workflow_mcp_trial.py` 指定服務的 MCP endpoint，並以 `--input` 選[卡匣基準](../../../scripts/verify/contracts/insert-support/cartridge.json)或[固定座基準](../../../scripts/verify/contracts/insert-support/socket.json)，以 `--output` 指定新的收據目錄。來源快照及服務需可用。升級配方版本後，以新 workflow 取得對應契約的收據。
