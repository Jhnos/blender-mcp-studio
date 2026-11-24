# V01.0R.02A 至 V01.0R.021

[回目錄](2026-10-27-lab-station-handoff-history.md)

### V01.0R.02A 封存接手

- V01.0R.02A：完整scripts/ci.sh --real（37008）terminal exit0，ci-motion-recipes.log所有hard gates green。T1／T2及全部真機回歸通過，包括正式MCP五套30案例、場景正常／例外恢復與非法輸入拒絕。無進行中CI。
- RouteFamily／fit_family加入既有純規劃模組，continue_route共用定長求解；MotionPoint與九段MOTION_FAMILIES加入既有情境資料。family與動作資料各先紅後綠（family-red.log、motion-points-red.log）；50focused及全專案mypy通過。
- 真機54828正反例通過但需290.29秒。重用既有「全配對碰撞檢查不等於每配對都要重建幾何」LESSON，96646計數負對照exit1，兩姿態單段取樣72次；區域快取後50962 exit0為18／18。每姿態重建、不跨姿態保留；完整同線自碰與異線配對不減少。計數守衛納入MotionFixture。
- 80234 terminal exit0，正反例降至208.51秒（motion-recipes-cached.log），原單套300秒期限不變。完整CI的engine-verification.json兩motion案例各62replay／558單段取樣；正例零hit，反例只拒絕pH lift(0,50)與mixed(10,50)。MCP重測新錨點，不讀tmp研究結果或舊通過旗標；family身份／尺寸不符拒絕。
- 62張motion-{path}-{head}-{forward}-{lift} PNG／blend由共用資料產生；兩頭mixed中間及pH raised-reach−20圖已目視檢查。46346編碼exit0，六组motion-{path}-{head}.gif完成；獨立framemd5核對lift／mixed11、raised-reach9個不同姿態，ffprobe確認800×680，63／51解碼幀，沒有物理補幀。
- 完整CI後21177 fresh開回arm-seated，再讀六承壓鏈與4導線夾通過，recipes-restored-formal.json保存。版本工具已升02A。
- 5S：沿用四個模組及兩單元檔，225／132／244／366行，均低於380警戒；無新增模組、公開工具或依賴。規格、MCP用法與R53同步；029與研究交接移下方歷史。生成證據留tmp，封存前22項文件／版本／預算守衛通過（83895 exit0）。

- 37008已terminal exit0，無進行中驗證。來源不變不需重跑完整CI；部署讀回的預期為02A、五套30命名案例，motion scope為62姿態。

### V01.0R.029與後續研究接手

### Verified facts

- 029後續研究：73058 terminal exit0，兩頭各raised-reach（抬100mm後前後−20到+20mm／5mm步距）及mixed（每步前2mm／升10mm），40姿態找到共用九段family，逐姿態replay零碰撞，mixed-discovery.json。69161 terminal exit0再合併原22純升降姿態，共62姿態搜尋及replay全通過；搜尋199.67秒、含replay311.10秒，combined-discovery.json。此為研究入口，尚未納入公開MCP情境或新完整CI；現有MCP仍029五套30案例。
- 18535 terminal exit0，用上述同一組控制點輸出combined-reach--20／+00／+20三張PNG與blend，+20圖已目視檢查，正式arm-seated已重新開回。研究無生產／測試來源變更；新資料暫留tmp/lab-station-route-engine。

- API52128部署exit0，正式MCP五套30案例讀回通過。
- V01.0R.029：重用candidates的定長求解為_fit_route，continue_route固定handle family／side且保持線名、長度、線徑和lead；新的單元先缺函式紅→綠，彎曲半徑約束先紅→綠。31focused通過，82599完整CI terminal exit0，ci-motion.log所有hard gates green；正式MCP五套30案例與場景正常／例外恢復、三拒絕控制均通過。
- 61476原工作位分支延續研究terminal exit0但有幾何失敗：毛細管11姿態通過；pH抬20／30mm異線包絡接近，40–100mm pH跨肘原family無解，continuation-discovery.json保留。不能改寫成通過。
- 新lab_cable_motion只負責跨姿態選擇，沿用lab_cable_routes.candidate_hit同一碰撞判準；68146共同分支22姿態search成功，89.1秒，motion-search.json含九段各姿態控制點及拒絕原因。還不是連續掃掠或材料證明。
- 新lab_cable_motion_checks提供資料式MotionFixture，正例與兩端清楚／中段固定方塊阻擋反例；MOTION_CASES與MCP第五套electrode-cable-motion已接線。新增模組前已查GitHub OMPL／PyElastica，無新依賴。55082 terminal exit0，正例22姿態通過，反例只在pH升50mm被方塊拒絕，端點距離35.46mm；217秒低於300秒既有套件期限。



- 完整CI後fresh開回arm-seated，六承壓鏈與4導線夾讀回通過，motion-restored-formal.json留證；mcp-verification.json重讀30案例。
- 22張motion-* PNG及blend由選定路徑直接產生，兩頭中間姿態已目視檢查。ffmpeg合成motion-capillary.gif及motion-pH_temp.gif，各800×680、6.1秒、61解碼幀／11不同姿態；52041編碼及獨立framemd5核對通過。沿用系統ffmpeg，沒有安裝Pillow或其他依賴。
- 5S：motion選擇169／fixture121／主fixture362／靜態走線334／純規劃208／案例271行，均未達380預警；指示75／7及skill150行。GitHub來源、MCP用法、R52與LESSON同步；028交接移入歷史。封存前22項文件／版本／預算守衛通過（30183 exit0）。

### Open failures

- 三條完整線已驗兩頭各11個升降取樣姿態並保持同一曲線分支；取樣之間的連續掃掠、前後伸縮／混合動作、實體接頭、材料／拉力仍未驗。Ø6mm是假設，每條底座200mm／跨肘150mm，加頭段220／170／170mm均僅研究長度。
- 候選配置雙頭同抬拆蓋仍有碰撞，一次一頭維修研究尚未進入共用情境。底座／LCD、電路、載荷與實體列印待完成。已向使用者詢問幫浦、壓力感測器、pH／供電板型號與線管外徑，未有回覆；可繼續機構驗證。

### Next step

- 本輪研究已全部terminal，無進行中Blender程序。將姿態抽象為含forward／lift／path的資料，沿用motion模組；不能只存lift而遺失前後位置。62姿態搜尋＋replay已超過單套300秒，下一步評估把離線選定family作可驗證參數資料，runtime只重驗全部姿態與負控制；不得直接加長期限或拆成各自重選不同family。尚未實作，先以TDD證明資料接線與完整覆蓋，再真機驗證。

- 82599已terminal exit0，無進行中真機程序。下一工程項目為前後伸縮／混合動作、取樣間隙的保守界限及單頭維修情境；不能只增加端點。部署讀回應為五套30案例。
- 後續以Scenario資料＋共用執行器＋可清理配件擴充姿態變形與單頭維修；MCP共用同一登錄，不複製逐版測試。走線仍用RouteCase／RouteSearchSpec。
- 正式場景tmp/lab-station-electrode-guides-aligned/arm-seated.blend，證據tmp/lab-station-route-engine/；完整工作站目標保持ACTIVE。



### V01.0R.028 封存接手

- API44157部署exit0；正式MCP目錄確認四套28案例。86288完整CI terminal exit0，ci-chain.log所有hard gates green；包含四套MCP28案例、正常／例外場景還原及三拒絕控制。
- V01.0R.028：擴充既有sample_chain／select_route.prefix，同線三段合併查接點、切向、半徑及非局部自碰；BundleFixture改讀配置路徑，異線全段納入occupied。無新模組或依賴；28focused通過，mypy／ruff格式通過（測試import排序曾失敗，已修正）。
- 研究45614因重載清單漏掉直接引用入口失敗，沒有執行幾何；改從研究入口推導closure，3544 exit0，九段各自淨空且各線串接無自碰。正式共用fixture 50657 exit0，10控制與三個九段姿態通過，chain-focused.json留證。
- sample_chain單元先缺函式紅→綠；CHAIN_CASES登錄先缺資料紅→綠；整批離線等待預算兩案例先紅→綠，按登錄套件數乘既有300秒，讀場景60秒及單一MCP期限不增。65792共用離線入口terminal exit0，chain-preview.log：10接觸、7線對線、4單段、4頭段組合、3完整鏈，共28案例通過。三張chain-*預覽已實際檢視，底座口仍是假定外部端點。



- 完整CI後fresh開回arm-seated並讀回六承壓鏈及4導線夾通過，chain-restored-formal.json留證。正式MCP量測報告重讀共28案例。
- 5S：走線326／配件346／規劃178／案例250行，指示75／7及skill150行，無新模組或依賴。R51、MCP目錄、走線說明與跨段LESSON同步；R50／R51表格斷行修正，027交接移入歷史保留。


### V01.0R.027 封存接手

- V01.0R.027：沿用lab_cable_routes加入雙線保守包絡／occupied候選排除；資料表新增7線對線案例與4三線組合情境，無新模組。GitHub查trimesh後保留既有KDTree。PairFixture先因缺pair_hit紅，補實作後通過；30focused測試、ruff及mypy通過。
- BundleFixture真機77405 exit1，bundle-suite.json保留：只抬pH/temp100mm時，pH150mm的43候選皆碰實體（下臂24／平台被動軸12／卡扣5／平台2）。86068固定170mm研究三姿態各三線通過，bundle-length-study.log／json留證；BUNDLE_ROUTES固定220／170／170mm，非裁線規格。
- 19560離線入口terminal exit0，bundle-final.log：8接觸、7線對線、4單線、4三線案例全通過；engine-verification.json保存量測。三線工作／分別抬高100mm三張PNG及blend已產出並目視檢查；放大保留線包絡反例須全因wire_contact拒絕。
- 部署API64673 exit0。15556正式MCP初始連線502、尚未進套件；健康檢查恢復後70943 terminal exit0，mcp-bundle-rechecked.log：三套23案例、場景完整還原、三拒絕控制及例外恢復通過。24112完整CI terminal exit0，ci-bundle.log所有hard gates green。


- 正式場景已開回arm-seated；一次讀回腳本誤用不存在的導線模組名後已修正，50652 exit0，六承壓鏈及4導線夾均通過，bundle-restored-formal.json留證。
- 5S：走線322、配件326、案例199行；指示檔75／7、專案skill150行，無新模組／依賴。來源、R50、MCP使用文件與研究範圍已同步，026交接移到歷史段落保留。封存前22項文件／版本／預算守衛通過。


### V01.0R.026 封存接手

- 測試模組化已於025封存。使用者明確更正為整合MCP（非MVP），授權公開目錄由九項擴至十一項；新增list_verification_suites／run_verification_suite。
- 新VerificationService經窄port取得typed量測，REST與MCP注入同一AppRuntime服務／序列化Blender port。目錄由同一案例表推導兩套：8接觸控制、4探頭走線；不接受任意程式或路徑。漏跑、重複、錯誤套件、偽造成功與未恢復場景均拒絕；真實檢查未通過則回passed=false報告。
- 公開驗證保留目前模型、原始transform欄位、關節屬性與選取，清除自己建立的物件和mesh。單獨正式MCP93114 exit0（mcp-final-rechecked.log）：12案例、未知名稱／多餘code／缺模型三拒絕、非預設姿態、例外恢復通過；獨立socket前後快照核對物件、網格、姿態、選取、目前檔案與render path。
- 矩陣指定恢復造成小數漂移，被獨立比較抓到；改保存原始變換欄位，未放寬容差。MCP重測51746曾在工具清單遇入口502，正式health恢復後93114通過；不是模型失敗。
- 完整CI5235排版失敗，T2時明確停止143，未進真機；格式修正後完整CI82324的chat讀回失敗即停。單獨3496回報0/1卻exit0，查明舊chat harness未判退出碼、WS90秒短於服務300秒。兩個負例先紅後綠，沿用VerificationSummary與固定五項涵蓋；先清理再量基線，WS360秒／oracle60秒。14 focused tests和mypy通過，97647真機5/5 exit0（chat-isolated-fixed.log）。
- 完整CI31824 exit1：T1/T2、REST／MCP／chat／readiness／batch通過，lab_station生成超過既有oracle180秒；日誌ci-mcp-complete.log。只讀barrier81472 exit0，確認背景生成完成。generator原採同一180秒oracle，現只對生成沿用正式GENERATOR_TIMEOUT_S=900，讀回／skip不變；新deadline測試先1紅1綠，修正後通過。V01.0R.026完整重跑30499 terminal exit0，ci-mcp-deadline.log所有hard gates green；包含新增MCP套件、完整chat五項與所有模型交付回歸。
- 正式arm-seated場景還原41822 exit0，六承壓鏈與required導線夾fresh重讀通過，mcp-restored-formal.json留證。34項文件／版本／架構／budget守衛通過。
- 5S：MCP adapter305、Blender配件212、新真機入口127行，指示檔75／7、專案skill150行；沿用Scenario／VerificationSummary與marker解碼，無外部依賴。架構SSOT／AST錨點、工具目錄、ADR007、R49、使用說明與兩條LESSONS守衛同步；HTML已實際渲染檢視，產物留tmp。


### V01.0R.025 封存接手

### Verified facts

- 測試已分層：`scenario_runner.py` 共用非空唯一案例／量測／必清理／完整涵蓋判定；`cable_route_cases.py` 8個接觸與4個實際姿態資料；`lab_cable_route_checks.py` Blender配件；原真機入口只保留連線、重載和finally開回正式檔。沿用VerificationEvidence／Summary，不新增測試框架。
- TDD：新執行器測試先因缺模組紅，再10項綠；案例矩陣與重載守衛後共21項通過。mypy及ruff通過。26793單獨真機terminal exit0，四路徑完整rows與024報告逐欄相等；`modular-equivalence.json`保留相等與8／4案例證據。V01.0R.025完整CI4762 terminal exit0、all hard gates green，日誌 `tmp/lab-station-route-engine/ci-modular-tests.log`。正式場景已fresh核對六承壓鏈與導線夾，`modular-restored.json`留證。
- 每例保存穩定名稱、expected、observed、detail及量測；量測例外不能被當成預期拒絕，清理失敗立即停，漏跑／重複／順序錯誤不可通過。六個表面案例各自建立並移除鏡射方塊；自接觸與正常直線都具名，不再手寫True表。host用finally還原場景，傳輸逾時仍須先排空。
- 5S：共用執行器88、案例93、Blender配件118、真機入口29行，均低於380预警；不新增外部依賴或公開工具。先查pytest GitHub／官方參數化文件並重用現有結果格式；13使用方式、R48與09來源同步。

### Open failures

- 模組化不擴大測試資格：四個走線案例仍各自獨立，整束線間距、跨段、中間變形與材料／拉力未驗。Ø6mm是假設；220／150mm不是裁線規格。
- 候選配置雙頭同抬拆蓋仍有碰撞，一次一頭的維修研究尚未進入共用情境。底座／LCD、電路、載荷與實體列印待完成。

### Next step

- **使用者最新要求：**測試也要模組化，並明確更正為整合到MCP（非MVP）。本輪先封存已驗證的共用測試，再提供固定目錄的list_verification_suites／run_verification_suite，經同一AppRuntime／序列化Blender port執行；不接受任意腳本。預計接觸控制與探頭端走線两套，測試後須恢復目前場景姿態／選取／臨時物件。此為明確授權擴充原九項公開工具契約，需同步schema／契約／真機測試與部署。

- CI4762已terminal exit0，無執行中的驗證。下一步實作上方使用者要求的MCP整合；真機仍串行，逾時先排空同一handle。
- 後續測試以Scenario資料＋共用執行器＋可清理配件擴充，不複製逐版測試腳本；走線仍走既有RouteCase／RouteSearchSpec。
- 正式場景 `tmp/lab-station-electrode-guides-aligned/arm-seated.blend`，研究／新證據 `tmp/lab-station-route-engine/`。下一工程項目仍為跨段／線間距與單頭維修情境。


### V01.0R.024 封存接手

### Verified facts

- 共用柔性走線入口已建立：`cable_paths.py` 純毫米曲線與保守細分、`cable_path_plan.py` 不可變邊界／搜尋配置與候選、`lab_cable_routes.py` Blender錨點量測／實體與自接觸檢查／呈現。後續變體只改 `RouteCase`／`RouteSearchSpec`，不複製生成器。
- V01.0R.024：18項曲線／規劃單元測試通過；單獨真機73888及完整CI28222均terminal exit0，all hard gates green；日誌 `tmp/lab-station-route-engine/ci-route-engine.log`。完整CI再次通過8個控制、4個單線單姿態案例與既有全部回歸。
- 毛細管頭段220mm研究長度，在工作／單頭抬高100mm的幾何候選分別拒絕39／19個候選後找到淨空線路；取樣最小曲率半徑約12.78／15.96mm。pH與溫度頭段150mm工作位亦找到候選。報告保存配置、錨點、控制點、長度上下界和拒絕原因。
- 曲線長度以弦長／控制多邊形長度夾住；碰撞半徑含取樣步距與曲線偏差餘量。終端只能接在實際外向表面，完全埋入、自接觸、穿透、半徑變大及鏡射網格有真機對照。保留全部有界候選，避免平順排序提前截斷可行路徑；新教訓与測試同步。
- 5S：現有023配置入口及69件讀回沿用；新模組142／157／276行，真機入口83行，低於380預警；無新依賴或公開工具。先查bezier GitHub與官方文件，來源見09-references；生成資料仍只在tmp。

### Open failures

- 以上四案例各自獨立，尚未證明整組線束、跨段線間距、中間變形、材料最小半徑、保持力與拉力。Ø6mm是假設；220／150mm不是裁線規格。
- cable-clearance仍是候選配置；雙頭同抬拆蓋有碰撞，研究的一次一頭298維修樣本尚未整合成共用操作情境。
- 整機底座／LCD、電路、載荷、材料及實體列印資格仍未完成，沒有可宣稱整機合格的製造STL。

### Next step

- 完整CI28222已terminal exit0，無正在執行的驗證。兩張毛細管預覽已檢視；正式場景重新開啟、fresh命令查六承壓鏈與導線夾，證據 `tmp/lab-station-route-engine/restored-formal.json`。Blender仍須串行，逾時先排空同一handle。
- 之後從同一走線入口擴充跨段／線對線與連續姿態檢查，另將單頭維修次序資料化。禁止複製逐版產生器或source字串替換。
- 正式場景仍為 `tmp/lab-station-electrode-guides-aligned/arm-seated.blend`；路徑研究在 `tmp/lab-station-route-engine/`，配置研究在 `tmp/lab-station-module-configurations/`。


### V01.0R.023 封存接手

### Verified facts

- V01.0R.023：完整 `scripts/ci.sh --real` 87822 terminal exit0，所有 hard gates green，日誌 `tmp/lab-station-module-configurations/ci-module-configurations.log`。T1/T2、既有電極臂完整動作／拆装／承壓／讀回，及新配置讀回均通過。
- `scripts/lab_electrode_module.py` 從主檔搬出93行零件建構；主檔306行，domain367行，clamp288行，未提高380行預警門檻。`ProbeHeadSpec`、`ElectrodeAssemblySpec` 與唯讀 `ELECTRODE_ASSEMBLIES` 保持尺寸／位置唯一來源。`build_scene(configuration, output=...)` 共用入口，輸出隔離，場景存 `electrode_configuration`。
- baseline 與 cable-clearance 均69件，共用入口連建原版、候選、候選重建：單殼／非流形、夾座與探頭實際14mm偏移、杯位−6mm、另一頭／腕軸／平台不變、重建不累加皆通過。`configuration-readback.json` 是整套CI中的證據；先前34509單獨重建亦通過。
- 原始配置測試因缺少規格介面而紅；76536實體差異檢查拒絕候選非流形。`_solid_boolean` 將中間清理收進共用圓角夾座路徑，再驗兩配置通過。13項配置／夾座、18項配置／預算／嵌入碼、50項相關測試通過，完整CI亦涵蓋；既有教訓「中間輸入有效」及「消費端須跟上參數」已有守衛，不重複追加教訓。
- 研究保留 `tmp/lab-station-full-route/README.md`：114姿態、298單頭維修取樣、出線候選與失敗證據；十份舊夾座字串替換腳本已搬到 `archive-generators/`，不得作新變體入口。跨肘51樣本研究仍見 `tmp/lab-station-cable-lift/README.md`。
- 84634 terminal exit0：baseline與cable-clearance保存檔重新開啟，場景配置與輸入規格相符，兩張PNG已目視；`baseline-saved-configuration.json`／`cable-clearance-saved-configuration.json`保留讀回內容。
- 5S：新增的是共用模組及其測試，不是另一份設計變體；無新依賴／公开工具。R46、13模組配置、09來源更新。先查cqparts／blender-cad並沿用本專案既有spec/instance模式，未取用外部程式碼。

### Open failures

- cable-clearance 是候選配置，不是通過整機資格的替代預設。兩頭同時抬起拆蓋會碰撞；一次抬一頭維修298樣本通過，但此操作順序尚未進入共用驗證情境配置。預設baseline維持原完整資格範圍。
- 毛細管端保留的走線候選仍碰撞；pH雙線僅工作／抬升端點找到淨空候選。完整路徑、固定端／可滑動點、跨段線間距、中間變形、材料最小半徑與拉力未資格化；Ø6mm是假設，180mm不是裁線規格。
- 目前模組是既有150mm臂與單／雙孔頭的家族；沒有宣稱任意臂長、孔徑、負載可互換。全走線、底座／LCD、電路、載荷、材料與實體列印仍待完成。

### Next step

- **使用者要求優先：**後續變體以不可變配置＋共用模組＋共用驗證進行，禁止再複製一份產生器或inspect.getsource後字串替換。先把走線研究的共通輸入／候選／檢查收斂成同一入口，再處理毛細管干涉；保存失敗案例作回歸。
- 規格在 `src/core/domain/lab_station.py`，零件建構在 `scripts/lab_electrode_module.py`，組裝入口在 `scripts/model_lab_platform.py`；配置真機閘門在 `scripts/verify/lab_electrode_readback_real.py::verify_electrode_configurations`，由既有lab_simple real入口呼叫。試作可直接傳dataclass，不改或複製建模函式。
- 已跑完整CI87822 terminal exit0，無執行中的驗證。Blender操作仍必須串行，執行中不改產生器；逾時先查同一handle。正式視圖還原guides-aligned/arm-seated，配置產出在module-configurations/，不要開舊offset-head當最新候選。


### V01.0R.022 封存接手

### Verified facts

- V01.0R.022：完整 `scripts/ci.sh --real` 8784 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-guides-aligned/ci-aligned-guides.log`）。先由舊 frame 觸發通道異側紅例，改位置／方向分離後通過；red-facing-recheck.json 留下再次注入舊方向的拒絕證據。初次 red-facing.log 僅收 stdout，原錯誤在工具 stderr，不把空檔當證據。
- 現行正式輸出 `tmp/lab-station-electrode-guides-aligned/`。只將前臂導線夾通道轉向與上臂同側，保留桿中心、尺寸、四件數量與原五金。90 通道／孔壁射線、8 徑向止擋、46 姿態、4140 插銷樣本、60 轉位樣本及完整肩轉位仍通過。
- guide-controls.json 四反例：缺件、穿桿、裝錯 parent、反轉實際網格；還原後重驗幾何。保存檔重讀及近照已核對。Blender 已還原新 arm-seated，restored-file-check.json 再查四導線夾及六組承壓鏈。
- 線路研究保留 `tmp/lab-station-cable-study/` 與 `tmp/lab-station-cable-sameside/`。原朝向加 6 mm 孔口直段，72 組只有 32 組找到保留候選中的實體淨空路徑；同側後為 72／72，但獨立挑線產生 18／144 個未通過線間距的配對，不能宣稱整組通過。
- 雙線改為共用控制柄／鼓出側，分別解固定長度。180 mm 的八姿態都有配對候選，27311 terminal exit 0：paired-structure-clearance.json 對全部可見實體通過 8／8。最小取樣半徑 17.272 mm、兩線中心距離下界 6.111 mm（Ø6 包絡餘量約 0.111 mm）；未指定材料通過半徑。paired-work／paired-service 圖與 blend 已產出，抬升圖已檢視。
- 5S：沒有新增生產模組／公開介面／依賴。routes 268、main 372 行；朝向與實際孔壁的正負對照沿用既有 real gate，研究脚本留 tmp。R45、規格、GitHub／igus 來源與鏡射方向教訓同步；研究曲線未加入正式產生器。

### Open failures

- 八個離散姿態不代表中間變形、迴圈不翻面、動作中的線間距、材料半徑／疲勞／拉力合格。研究最小間距很小，不是實物公差資格；180 mm 不能當裁線指示。
- 導線夾沒有已驗證的軸向抓線能力；固定夾間段長只是邊界條件。尚需定義探頭到基座的完整路徑、兩端固定點、總長、夾孔滑動及鬆弛餘量。
- 其餘肩角與連續掃掠、螺紋／彈性預緊、工具／手指空間、軟襯／卡扣保持力、底座／LCD、載荷及實體列印仍未資格化。線材外徑、實際容器／探頭／板件、負載、材料、溫度／液體與精度資料未齊；沒有現行整機製造 STL。

### Next step

- 8784、27311 均 terminal exit 0，沒有執行中的驗證。先釐清完整線路的固定端與可滑動導引點，再將雙線共同路徑接到中間動作檢查；保留真實未確認的線徑／彎曲半徑假設，不能拿離散曲線當柔性力學結果。
- 從 paired-structure-clearance.json 的八組候選接手；readme 記有研究腳本與早期失败。工作／抬升研究檔是 paired-work.blend／paired-service.blend，正式檔是 guides-aligned/arm-seated.blend。研究曲線只覆蓋跨肘段。
- guide_frame 將桿中心位置與通道朝向分開；兩頭各自同側。不要回復「role 決定通道方向」。導線夾直接 parent 到臂，不重複加入肩變換；相對 take-up 不可累加。
- 真機仍串行，執行中不改產生器。開檔後用 fresh 命令；超時先排空。新模組先查 GitHub，render 379 行，新增呈現前按責任拆分，不能縮寫規避預算。後续仍需底座／LCD 及物理資格。


### V01.0R.021 接手事實（歷史）

### Verified facts

- V01.0R.021：完整 `scripts/ci.sh --real` 86223 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-guides/ci-guides-phased.log`）。領域測試先缺類別紅，再 21/21 通過；完整動作 study 56519 exit 0，31 focused tests 通過。
- 現行輸出 `tmp/lab-station-electrode-guides/`。四個可換沿臂導線夾，不增加金屬五金；毛細管單通道、pH／溫度雙通道。暫定線外徑 6 mm、孔 6.4 mm、側口 4.8 mm、壁厚 1.6 mm，夾在既有 8 × 12 mm 臂上。實際線徑未確認。
- 四件均單一封閉網格；90 個孔壁射線及 8 個徑向止擋樣本通過。缺件、錯誤父物件與撞臂三反例均拒絕。導線夾直接隨所屬臂運動，既有動作、退齒、收隙、拆卸及肩部 176 狀態轉位均包含導線夾障礙檢查。
- 首次完整 1474 在合併動作命令 300 秒逾時，背景完成後只讀排空。改為两頭串行獨立驗證再合併報告，保留全場情境；phase-equivalence.json 確認與拆分前相同的 46 姿態、4140 插銷樣本、60 轉位樣本，以及姿態清單／齒位清單一致。86223 完整重跑通過。
- guide-file-check.json 由保存檔重新讀回；導線夾近照及 arm-seated 全機圖已檢視。Blender 已還原 arm-seated，restored-file-check.json 再查四導線夾與兩頭肩／肘／腕六組承壓鏈。
- 5S：新 routes 模組建立前已查 GitHub Cable Clips／slide-n-snap，來源在 09-references.md；未複製外部碼或新增套件。guide 規格屬純領域，幾何與檢查隔離；main 372、closure 364、motion 362、render 379、driver 371 行，低於 380 警戒。R44／規格／導航同步，生成物僅留 tmp。

### Open failures

- 跨關節線材迴圈、彎曲半徑、夾片彈性與保持力、軸向防滑仍未資格化；剛體止擋不能證明卡扣可裝拆。Ø6 mm 是包絡假設。
- 其餘肩角與連續掃掠、螺紋／彈性預緊、工具／手指空間、軟襯、底座／LCD 保持、載荷與實體列印未資格化，無現行整機製造 STL。實際容器／探頭／板件尺寸、負載、材料、溫度／液體及浸入精度資料仍缺。

### Next step

- 86223 terminal exit 0，無正在執行的驗證；下一步依實際導線夾錨點建立跨關節鬆弛迴圈與路徑檢查，再續底座／LCD。線徑未知不等於吻合實物，仍用明示假設包絡。
- guide_frame 定義臂局部座標；上／下臂通道分居不同側，跨肘需處理軸向偏移，不能直接穿關節。導線夾父物件是所屬 arm，避免肩部整組變換重複套用。尚未建線材曲線。
- 真機串行且執行中不改來源；build、每頭 verify、render、反例各獨立 300 秒。build 清除舊 phase 報告，第二階段缺第一階段即失敗。開檔後 fresh 命令讀回，逾時先排空。
- 新模組先查 GitHub；render 379 行，新增呈現前需移既有責任或合適拆分。工作檔 arm-seated 六關節貼合；service-seated 只兩腕貼合，肩肘退開。既有相對 take-up 不可累加。
