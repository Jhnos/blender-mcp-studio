# 上臂、網格與整合研究

[回目錄](2026-10-27-lab-station-handoff-history.md)

## 歷史驗證紀錄

### 上臂修整與全配對研究（封存前原始紀錄）

### Verified facts

- 3168完整CI27464 terminal exit0、all hard gates green。521e43讀回本輪MCP11套46案例、各套passed／scene_restored及5全域控制全true。ac34ff開回正式arm-seated，八網格＋壓扁反例、六就座鏈及四導線夾通過，upper-restored-formal.json保存。無live工作。下一步5S／升版／checkpoint／部署，來源尚未封存。

- 本輪機構階段完成後engine-verification.json獨立host遞迴讀回46個案例，全部evidence.passed且expected==observed。27464仍live，3141實讀MCP子程序18050執行1:06，Blender CPU94.2%；目前只有離線全綠，尚未正式MCP／整輪CI完成。

- 3139輪詢確認本輪simple two-link study PASS，84999機構階段完成；27464仍live，後續正式MCP註冊驗證繼續。尚不能宣稱整輪CI完成；來源/runtime保持凍結。

- 79ac4d新局部守衛匯出資料的六薄障礙控制exit0：三探頭×正反向，路徑中間插入0.1mm障礙，起終距離均大於1e-6m、六者全部blocked，fcl-guarded-obstacles.json保存並host重新assert。沒有操作Blender或變更源碼；27464仍live（3107），84999當時6:17／Blender CPU160%。

- httpx2隔離完整headless8194 exit0：tests/unit＋tests/e2e合計1166 passed in23.54s，httpx2-headless.log保存；正式依賴仍未改。既有pyproject將httpx列runtime，TestClient新偏好屬dev依賴候選，應在當前真機CI完成後另行宣告及驗證。27464仍live，84999子程序4:52、Blender CPU129%，無terminal結果。

- httpx2隔離相容性前進：本機Starlette1.3.1的TestClient優先import httpx2，未安裝才警告fallback httpx。38129在tmp/httpx2-compat-env（system-site-packages）只安裝隔離httpx2 2.13.1／httpcore2 2.13.1等；59812隔離環境tests/e2e 71 passed in3.51s，httpx2-e2e.log。正式環境／依賴檔未改；尚須完整headless與宣告依賴決策，不能當技術債已結案。CI27464仍live，來源/runtime凍結。

- 3091／3ea56f確認同一27464 live；T1/T2、REST／MCP／對話、readiness／batch、工作站fit／lift／clamp／左右arm契約皆PASS。14c108實讀lab_simple_verify_real子程序84999與Blender CPU162%，無terminal錯誤；來源/runtime保持凍結，先等同一handle。

- 54255離線全配對穩健性exit0：同一局部守衛匯出資料，正反向×1e-8／1e-7／1e-6m共六輪，每輪1520 clear且invalid空，合計9120；fcl-all-guarded-robustness.json獨立host readback已assert。未並行碰Blender；完整CI27464仍live，T1/T2及REST／MCP協定PASS。裕量比較仍非求解器全域誤差上界／自交／任意運動資格。

- 最新完整CI27464 live（aa4a76），ci-upper-refined.log；來源及runtime凍結，不並行操作Blender。研究匯出已在局部三角化後、世界變換前檢查有限值／封閉／非零面積；b6841e正確拒絕舊上臂。11509修正場景19件／141網格／1520配對、無排除，finally正式場景恢復；7013全1520 clear、無invalid網格，3.06秒，fcl-all-local-guarded.json。此為既有拆卸純平移研究，不是全機任意動作／自交／數值全域誤差／負載資格。下一步先輪詢同一27464。

- 上臂永久守衛擴至八件：31f8e9先RED S_capillary_upper零面積；c8ef41共用refine副本GREEN。build_scene最終邊界擴至兩上臂，93027重建及八件／八壓扁反例通過（兩上臂各9382三角）。研究host後段錯誤沿用前一command的m而失敗，90913f改fresh runpy後平台／導線夾／前臂stack／腕幾何全通過；finally正式場景恢復。upper-build/generated.blend保存。ruff／format／diff通過；未完整CI／提交／升版，無live工作。

- 新研究43546 exit0，export-refined.log：BEAUTY三角化暫存mesh＋Python double世界變換，19件／141網格／1520配對、excluded空；finally正式場景恢復。translation-all-refined.json保存。79326離線fcl-all-refined.json全1520 clear、3.08秒、invalid空。
- 獨立局部檢查cd7245 RED：refined-local-audit.json共83可見物件，S_capillary_upper一個zero_area，其餘零；所有nonmanifold零。世界座標數值擾動掩蓋局部退化，故上述全綠不具資格。來源尚未改，無live工作。下一步上臂最終來源修復及匯出前局部守衛，不可改容差掩蓋。

- 完整 `scripts/ci.sh --real` session8268已terminal exit0（d59a2c），ci-refined-mesh.log所有hard gates green。正式MCP十一套46案例逐套passed／scene_restored，五全域控制全true；離線46案例亦通過。
- 共用refine_closed_mesh只在最終兩平台及四導線夾邊界運作；保留封閉、非零面積、原頂點子集與1e-8m位移預算。重合及共線正例、開放及過量合點反例、冪等均由既有真機入口執行。
- 六件生成網格獨立double面積與有向邊驗證、六壓扁三角反例通過。完整回歸後df6114開回正式arm-seated，fresh command六就座鏈與四導線夾通過；refined-restored-formal.json保存。來源修復不代表全行程碰撞或負載資格。
- 02F a4163f1已推送；checkpoint20856 exit0，API部署53435 exit0，b207ca／ce1375正式讀回版本02F、11工具／11套46案例、Blender connected及三服務監聽，refined-deployed.json保存。5S已將研究紀錄搬入歷史；共用函式沿用既有模組，無新依賴，readback370行、主驗證379行，未達380預警。無執行中的Blender工作。


### 網格修整與連續平移研究（封存前原始紀錄）

### Verified facts

- 最新3034／48af72：本輪正式MCP已PASS；mcp-verification.json更新時間1791031787.636785，獨立assert確認11套46案例、每套passed／scene_restored及5全域控制全true。rotary lift亦PASS。8268仍live，3039 poll未terminal；後續機構閘門繼續，來源/runtime凍結，不能宣稱整輪CI完成。

- 8268仍live，3009 wait已確認simple two-link study PASS，lab_simple子程序已退出，當前子程序44909為verification_mcp_verify_real。ec1628獨立讀取本輪engine-verification.json共46筆，逐筆passed與expected==observed全true。兩頭移位／拆裝循環正例及指定障礙皆涵蓋，尚不能宣稱正式MCP或整輪CI完成。來源/runtime持續凍結。

- 最新CI **8268 live**，ci-refined-mesh.log；T1靜態全通過、T2 Python／Web全通過，T3 LaunchAgents／REST／MCP已通過。源碼／runtime凍結，先輪詢同一session，不要並行Blender／重启。更新交接時未完成整輪。
- b1488f補永久excessive控制：只在runpy函式globals替換bmesh proxy，故意remove_doubles用1e-6m、輸入待移除點距5e-8m；守衛準確以vertex displacement budget拒絕且snapshot未變，finally還原proxy。四種合成情境同入口全通過，readback370行，ruff通過。没有新增生產依賴或模組。

- 最新來源邊界取代下方前輪實作：refine_closed_mesh僅在model_lab_platform.build_scene完成各齒面後修整兩平台，以及build_guides完成局部座標後修整四夾。finish_arm已回原樣；在每個中間finish加守衛會於S_capillary_upper中途失敗（60687），未放寬門檻。
- 永久verify_generated_triangles接到verify_saved_electrode，独立以Python double叉積及有向邊計數驗六件loop triangles，每件附純資料壓扁面負對照。舊檔236f95 RED；完整來源初跑40175亦抓到S_capillary_platform退化，不只pH平台252。
- 毛細管平台退化為三個不同但完全共線的頂點（最短邊1.62348e-5m），微焊接無法處理。capillary-edge-flip.log副本驗證最長共邊旋轉對角線後零退化／封閉、頂點逐值不變、volume_delta0。永久合成共線四面體先f632eb RED，再3ad7c6 GREEN；與重合頂點、開放拒絕不變、冪等共用同入口。修整仍保留1e-8m頂點預算，沒調寬。
- 45733完整build_scene GREEN，refined-final-boundary-green.log／generated-triangle-check.json：平台6242與6690三角面、四夾376／376／814／842，六件與六負對照通過。研究generated.blend已保存，finally開回正式arm-seated。refined-functional.json平台144孔位射線、四導線夾孔道／止擋與forearm_stack／wrist_geometry通過；refined-build/overview.png已檢視。沒有完整連續、負載或實體結論。
- 最新ruff與全域mypy dc47ad exit0；新增非空輸出守衛後38ecc3合成控制再次通過。無live工作、未完整CI／提交／升版，正式仍02E。下一步位移拒絕控制、完整真機回歸及1520配對精度問題。

- 本輪永久化：scripts/blender_mesh_primitives.py新增refine_closed_mesh，副本BEAUTY三角化、必要時1e-8m焊接；要求封閉／非零面積／候選頂點為原頂點子集／原頂點至候選最大距離不超1e-8m，通過才寫回。接入finish_arm封閉回退及build_guides完成局部座標後。未提交，VERSION仍02E。
- 永久控制verify_mesh_refinement已接既有lab_simple_verify_real入口：缺函式先RED（KeyError），加入實作後GREEN；封閉退化四面體修復、開放網格拒絕不變及冪等。40717再次通過，並重播標準pose來源：平台最後UNION仍252退化，finish後3340頂點／6690面／零退化／零非流形。證據platform-teeth-refined-stage.json；finally正式檔已重開。
- 74101四導線夾從來源重建，逐三角double面積皆非零；既有孔道／止擋幾何檢查通過，refined-guides.json保存；finally正式檔已重開。ruff全修改檔與全src/api/scripts mypy（37773）exit0。完整CI、全1520配對、部署尚未跑，無live工作。

- 清理候選研究：platform-cleanup-study.json顯示既有1e-5m焊接產生2非流形邊、dissolve後3，觸發finish回退；1e-8m副本焊接可零退化且封閉。cleanup-functional-study平台／四導線夾／六就座链通過，但獨立雙向頂點距離1.1817e-8m超預定1e-8，RED保留，不放寬門檻。
- 67726移除不必要dissolve後exit0：weld-functional-study.json平台／導線夾／六就座鏈通過，weld-independent-study.json兩件double面積零退化、水密／面向一致；平台雙向頂點距離max9.77890585e-9m、導線夾6.98491931e-9m，候選至原頂點皆0。relative volume delta6.67e-10／9.30e-9。只操作data副本、finally恢復，正式檔未改；這是來源修復候選，尚未永久TDD／完整回歸。

- 72576標準生成姿態重播精確重現平台缺陷：挖齒座／finish後1105頂點、2216多邊形、零退化；最後齒面UNION後3686頂點／4435多邊形、252退化，finish後3686／7382仍252，與正式檔一致。platform-teeth-canonical-stage.json保存；91162先在已就座姿態重播最後0退化，證明必須還原實際生成姿態，不可用錯場景的綠燈取代。兩次均finally恢復暫時函式及開回arm-seated，無live工作。
- joint_boolean已在target局部毫米執行，不是單純未換尺度；下一步檢查最後UNION的相對變換與finish_arm清理回退，不能假設再改單位即修復。

- 33767平台來源分階段研究exit0：從lab_electrode_module.build的AST擷取原平台建構段執行（不重寫幾何），逐次Boolean／finish／bake量測。中途Boolean產生1／4／22／32等退化三角但finish均清至0；最終819頂點／1645多邊形、零退化／非流形0，platform-stage-study.json保存。暫時函式globals包裝已finally恢復，研究物件移除，host finally重開arm-seated。故现有252退化的來源仍需追後續electrode_joint_teeth tip流程，不能把基礎平台建構当已定位根因。

- 獨立三角化研究：triangulation-independent.json六副本頂點逐值不變，relative volume差最大1.77e-9；BEAUTY＋double世界變換後五物件局部／世界零面積皆0，上方pH導線夾局部仍1（世界變換浮點擾動變非零不算修復）。全部水密／面向一致。
- 表面旁證工具自身尺度失效：triangulation-self-meter.json同網格對自身取樣仍報最大0.177mm；換毫米座標後triangulation-surface-mm.json自身誤差<1.1e-7mm，雙向各64面心取樣偏差<8.5e-7mm。這只是取樣旁證、非全表面Hausdorff證明；不能使用公尺尺度的原始closest_point_naive數字判形狀改變。
- coincident-vertex-study.json在記憶體副本試微小焊接：pH平台1e-12m可移除117重合點且保持封閉／體積，但bmesh零面積面仍73；1e-9m仍33，上方pH導線夾仍1。bmesh面積判零與double三角面判零計數不同，不可混用。沒有修改正式物件；仍應定位來源而非逐步放大焊接距離。

- mesh-degeneracy-study.json定位：七物件無modifier且原多邊形均零非流形邊；LCD背殼不是原始開口，loop-triangle輸出才非水密／退化。lcd_front及部分導線夾退化源於mathutils世界座標float精度，Python double矩陣乘法可消除多數；不可把旋轉後極小非零面積當修復原始退化。pH平台原有252零面積多邊形／局部三角，來源含重合頂點；其餘多為共線三點的三角分割問題。
- triangulation-options.json只操作記憶體副本：LCD背殼BEAUTY／BEAUTY、ALTERNATE／BEAUTY及SHORT_EDGE／BEAUTY均零面積面0／非流形0；EAR_CLIP在背殼引入2非流形邊。yaw_bolt各候選零面積0／非流形0。沒有修改或儲存正式物件，尚需獨立double面積／體積／表面偏差驗證，不能只採bmesh自身報告。

- 完整配對研究：7527初匯出19件／1463配對，排除清單揭露既有prefix未含LS_REF_lcd_pcb／touch_glass／terminal_allowance；78074改收全場可渲染mesh，19件／141去重world網格／1520配對、excluded空，host finally已開回arm-seated。98232全配對exit0：1387clear、133unknown_topology，2.74秒；fcl-all-pairs.json保存，不能宣稱全綠。
- 133不確定對應七物件：LS_FIT_lcd_back非水密且4零面積三角；lcd_front1、capillary_lower導線夾6、pH_lower20、pH_upper16、capillary_yaw_bolt1、pH_temp_platform605零面積三角。後六者水密且面向一致。尚需區分三角化退化與原始幾何缺陷；不直接丟棄面或豁免。正式模型／程式尚未變更。

- 96839實際候選穩健性研究exit0：22配對×正反向×1e-8／1e-7／1e-6m裕量共132全clear；三探頭×正反向六個0.1mm薄障礙控制皆blocked，起終表面距離均大於1e-6m。fcl-actual-robustness.json已host逐項assert。此為匯出網格上的研究，不改正式場景；各裕量通過不等於已證明求解器全域數值誤差上界。

- 實際候選研究：17318匯出19件／22候選網格exit0，host finally開回arm-seated；10420離線FCL距離／分離平面／區間與初始包含研究exit0，22候選全clear、共928查詢、量測1.81秒，fcl-actual-candidates.json已核對。只涵蓋匯出的22候選純平移，尚非全流程／線路／自交資格，數值誤差裕量1e-8m尚需量化契約；不能直接升為正式驗收。
- 隔離環境新增trimesh5.1.1／rtree1.4.1（32882 exit0），正式依賴未動。fcl-solid-controls.json七控制通過：雙向包含、分離、開放網格、錯誤面向、空網格、第二分離成分內藏。contains採三方向結果一致，表面間隙先大於裕量才判內外；拓樸只驗有限／水密／一致面向／非零面積／正體積，沒有自交證明。

- 分離平面研究GREEN：fcl-plane-controls.json同90案例全符合預期、max_queries=1；使用nearest-points只建議方向，實際以所有頂點沿法向投影及整段平移投影界限獨立驗證，無法分離則回原中點距離界限。此前18個near_clear RED保留，沒有增查詢預算或改預期。
- fcl-hole-controls.json六案例全通過：兩方向的穿孔clear各21查詢／11葉區間；撞孔壁與孔內薄障礙各1查詢blocked。六案例兩端皆零表面碰撞，證明非只看端點且沒有凸包填洞。仍須初始實體包含、mesh有效性與數值容差契約，尚未用於22組實際候選或正式MCP。

- FCL靜態距離研究：fcl-distance-controls.json共450筆（3方向／3尺度／正反向／5橫向間隙／5位置含重複）全部符合解析無號表面距離。fcl-containment-control.json顯示內藏小盒表面距離0.45且零接觸，故必須另做實體包含，不能據正距離宣稱無重疊。
- 區間研究fcl-interval-controls.json共90案例：72符合預期，18個near_clear在10000查詢預算耗盡回unknown，沒有被當成clear；預算0亦unknown。此方法以中點表面距離大於半段最大位移＋尺度誤差裕量證明區間，擦邊允許blocked／unknown。極近平行路徑的全位移界限過於保守，尚未達實用資格；下一步研究可驗證的投影分離平面／方向界限，保留本次RED，不以增加預算或改預期掩蓋問題。

- 擴充CCD研究RED：fcl-expanded-controls.json涵蓋3方向×3尺度×正反向×穿越／避開／近擦邊兩側／精確擦邊×重複2次，180筆中94不符解析碰撞／接觸時間，42組重複結果不同。每次重建全新網格後fcl-fresh-controls.json仍80失敗，但重複差異歸零。先前三案例通過不足以採用；目前polynomial與CA都不具本案資格，不接入正式MCP。此為隔離包與研究呼叫方式的觀察，尚未判定上游根因。

- FCL研究：91643隔離venv安裝python-fcl0.7.0.11／numpy2.4.6／Cython3.3.0成功，正式環境與依賴未動。6294初始變換網格控制顯示CA漏掉薄障礙／擦邊，polynomial結果忽略固定件初始變換的表現（避開誤報、時間錯誤），不能直接採用。頂點先轉世界座標、初始transform identity後，polynomial三案例正確，穿越／擦邊時間0.4625與解析值相符；CA仍漏報。fcl-controls.json與fcl-controls-world.json保存，已用獨立host assert核對。尚須新鮮幾何／重複呼叫副作用、任意方向／縮放／反向／孔洞／包含與不收斂控制，再用於22組候選；無連續資格結論。

- 02E封存完成：bd50242已推送，checkpoint94039／push65038／API部署24852／正式讀回64037皆exit0。cycle-deployed.json實讀02E、11工具、十一套46案例，三服務監聽，封存後工作樹乾淨。
- 連續平移研究74926 exit0：重用既有凸包／包含檢查，19移出件產生22組保守包絡相交候選，translation-hull-study.json保存。多數涉及孔洞、襯套及螺栓；不能把包絡相交視為實際碰撞，也不能直接豁免。67683初跑只因清單預期17而實際19失敗，修正研究計數後重跑。host finally已開回arm-seated，無執行中工作。下一步需解析這22組或採能保留凹形孔洞的平移掃掠；未更改正式程式或新增依賴。

- V01.0R.02E封存準備：61711完整 `scripts/ci.sh --real` terminal exit0，`tmp/lab-station-route-engine/ci-cycle-complete.log` 全部hard gates green。離線與正式MCP十一套46案例逐項通過；各套scene_restored及五項全域控制全true。
- 完整CI後開回正式 `tmp/lab-station-electrode-guides-aligned/arm-seated.blend`，fresh oracle核對六就座鏈與四導線夾，`cycle-restored-formal.json`通過。無執行中的Blender工作。
- 同一不可變ClampStep資料驅動毛細管208／pH260步依序拆卸與反向重裝；移出件保持原位置並列入障礙，九段線路全程檢查。兩套MCP正式入口192.50／230.00秒；原始變換欄位的正常及callback中斷還原、指定障礙及故意遺留1mm反例均驗證。
- 兩張cycle-extracted PNG已實際檢視；維修移出件需手持支撐，非正常組裝懸浮。線長及Ø6mm仍為研究假設，不能作製造規格。
- 5S：研究細節移入歷史，沿用既有純資料／fixture／service邊界；無新增模組、依賴或公開工具。純資料238、維修fixture363、主fixture375行，未達380警戒。既有原始變換還原LESSON適用，不重複新增同義教訓。


以下為逐輪證據與當時的下一步；接手只依上方現行段落與任務索引，不能將歷史下一步重新當成主線。

### V01.0R.02E 整合研究交接（封存前）

### Verified facts

- 61711完整 `scripts/ci.sh --real` terminal exit0，ci-cycle-complete.log 全部hard gates green。新正式MCP報告十一套46案例均passed、expected等於observed、每套scene_restored=true，五項全域控制全true；離線46案例此前已核對。完整CI後重新開回arm-seated，fresh oracle量測六就座鏈與四導線夾通過，cycle-restored-formal.json保存。尚未本輪升版／提交／最終部署。

- 55718兩張cycle-extracted預覽terminal exit0，六就座鏈與九段線路通過後出圖；兩張PNG已實際檢視，維修移出件需手持支撐，非正常組裝懸浮。26161完整靜態CI terminal exit0，T1／T2全部hard green，ci-cycle-static.log；T3待下列完整執行。74218 API預檢部署exit0，canonical MCP實讀11工具／11套46案例且health connected，cycle-preflight-catalog.json保存；版本仍02D，尚未本輪封存。5S：純資料238、共用維修fixture363、主fixture375，未達380；新控制加入既有MCP verifier，無新模組／依賴，沿用既有架構邊界。
- 9487正式登錄入口terminal exit0：毛細管192.50秒／pH230.00秒，各正常＋指定障礙兩案例passed、restored=true，均在300秒内；cycle-registered.json已讀。永久MCP verifier加入移動1mm後callback中斷的raw欄位還原檢查；52542正例通過，34323故意遺留1mm能被拒絕。研究注入初次清理因跨oracle命名空間變數不保留而失敗，60846由被注入函式globals恢復runpy並確認名稱run_path，正常控制重跑通過；cycle-restore-controls.json保存。沒有殘留patch。
- 78664 ordered-clamp-cables terminal exit0，298.37秒：兩頭208／260合計468列，機構與九段線路零hit，逐列已核對。所有移出實體持續列入障礙，研究結果ordered-clamp-cables.json。
- 既有純案例檔新增ClampStep／clamp_cycle_steps，完整絕對組位移描述兩螺栓、夾蓋組、各探頭組；反向重播同一資料。7項介面缺失先紅後29案例綠，登錄缺失KeyError紅後30綠；ruff與全mypy通過。新兩套cycle沿ServiceFixture／run_service_cases，來源目錄十一套46案例，公開工具不增；尚未部署。
- 36846共用拆裝執行器缺介面真機RED；47968GREEN，兩頭208／260樣本，正常／callback中斷都逐物件raw transform還原相等。重裝幾何包絡位移上界毛細管0.0000149012mm／pH0.0000149302mm，小於0.001mm；ordered-fixture-study.json記錄，取代先前無單位matrix殘差。helper不排除已拆件障礙，finally恢復原始欄位，尚需永久化此恢復正反例及正式全CI。
- 02D封存完成：5809ed4已推送；checkpoint74227、push81767、API部署98575及正式讀回全部exit0。transfer-deployed.json實讀02D、11工具、九套42案例，三服務監聽，工作樹封存後乾淨。
- 70517順序拆裝機構研究exit0：先兩螺栓−25mm，再夾蓋／螺母／外半襯＋25mm，再各探頭／內半襯＋25mm，隨後反向重裝；所有移出零件保留實際位置，不使用removed豁免。毛細管208、pH260合計468樣本零網格碰撞，ordered-clamp-study.json保存。83827初跑以1e-8矩陣殘差assert退出未產報告；70517用1e-6變換殘差門檻通過，但尚未記錄實測殘差，正式化時需記錄並以尺寸單位判定，不能稱精確還原。
- V01.0R.02D：完整 `scripts/ci.sh --real` session17505 terminal exit0；`tmp/lab-station-route-engine/ci-transfer-complete.log` 全部hard gates green。離線及正式MCP九套42案例逐項通過；MCP每套scene_restored與四項全域還原／非法輸入控制全true，已重讀新報告。
- 兩套單頭transfer各188取樣，14階段、13個相鄰邊界狀態一致：工作位鬆鎖、退齒、位移、轉腕、復位、維修位就座；另一頭全程保持鎖定。三關節干涉／已就座面隙與九段線路共用檢查，中途指定障礙反例各一列通過。終點採indexed_target(3,0)，前移4.637651516mm／抬高114.711320431mm。固定取樣不是連續運動資格。
- ServiceState／ServiceStep加入既有純資料檔，由同一ServiceFixture執行；MCP／離線共用入口，沒有新模組、依賴或公開工具（仍11項）。非有限、矛盾、陣列形狀／可變性、流程分派、障礙辨識均有先紅後綠證據，詳歷史。
- 完整CI後重新開啟正式arm-seated，再以fresh oracle量測六就座鏈與四導線夾通過，`transfer-restored-formal.json`保存。正式場景仍是`tmp/lab-station-electrode-guides-aligned/arm-seated.blend`；走線配置為`tmp/lab-station-module-configurations/cable-clearance.blend`。
- 兩張`transfer-seated-{head}.png`／blend由通過狀態重建，產圖前六就座鏈與九段線路再驗；圖片已實際檢視。線長與Ø6mm是研究假設，不能作裁線／製造規格。
- 5S：研究交接移至歷史；純案例201、配件250、主fixture375行，AGENTS75／CLAUDE7／project skill150。R55、MCP使用說明、機構文件與LESSON同步；架構仍使用既有資料／fixture／service邊界，沒有新增依賴方向。生成證據留tmp。

### Open failures

- 固定取樣不是連續掃掠、任意雙頭組合、材料／拉力或負載資格。新cycle已覆蓋保留移出件的完整依序拆卸／重裝取樣；螺紋、工具／手部空間與移出件支撐尚未資格化。
- 基座／LCD、電路與接口、載荷及實體試印未完成。幫浦／壓力／pH前端／供電板型號與線管外徑已詢問未答，不阻擋機構後續工作。
- Starlette TestClient偏好httpx2的警告仍待隔離環境相容性驗證；先前只有dry-run，未安裝或修改依賴。

### Next step

- 完整CI與正式場景讀回已通過，無進行中Blender工作。下一步整理交接／5S、升版／CHANGELOG／提交checkpoint／push／最終API部署及版本讀回；目前版本仍02D。
- 全工作站保持ACTIVE；延續共用資料／執行器，不重寫逐版測試。依使用者持續推進要求，checkpoint後繼續，暫不要求清除對話。



### V01.0R.02D 整合研究交接（封存前）

### Verified facts

- 95560 transfer-registered terminal exit0：兩套正式入口各兩案例全通過、restored=true；毛細管201.65秒／pH253.03秒，皆小於300秒，transfer-registered.json保存。82098兩張transfer-seated-{head}.png／blend產出前重新量六就座鏈及九段線路，已實際檢視，pH圖已展示。
- 86162 scripts/ci.sh terminal exit0，ci-transfer-static-final.log全部hard gates green。85563／41593先因container-narrowing守衛拒絕（formatter把說明移離呼叫），修正typed欄位不變式註記後獨立守衛及完整CI綠。關節三元组形狀／可變list反例先紅後38focused綠。沒有新模組；純案例202、配件250、主fixture375行；AGENTS75／CLAUDE7／skill150。
- 49447 API預檢部署exit0；啟動前約48秒尚未監聽，未重啟或改期限，live程序sample顯示事件迴圈，稍後health connected。43830 canonical MCP清單exit0，transfer-preflight-catalog.json實讀九套42案例。版本仍02C，這是完整CI前載入，不是本輪封存或完成資格。R55、MCP說明、機構文件及流程銜接LESSON已更新。
- 59180完整共用資料重播terminal exit0，376列全通過、416.89秒；另一頭保持三關節全鎖緊，indexed-full-transfer.json保存。新transfer兩套各一頭188取樣＋獨立中途障礙控制已登錄SERVICE_CASES（預期正式目錄九套42案例），沿用ServiceFixture／run_service_cases，不新增模組／依賴或公開工具。
- 轉移分派反例先紅（transfer-control-red.log，誤走verify_clamps）後59799真機綠；指定中途障礙被拒絕、只有一列控制觀察。控制辨識守衛擴含transfer，無關碰撞不得充當指定障礙。新登錄先KeyError紅→21案例資料測試綠；合計37focused與ruff／全mypy通過。順帶修正離線摘要被service_results覆寫而報錯單線案例數。尚未完整CI／部署／升版提交。
- 60782 indexed-closure-sequence terminal exit0，180列機構／九段線路零失敗（185.2秒）；工作位鬆鎖與維修位收緊各三關節，已就座關節逐列量面間隙。新ServiceState／ServiceStep及service_transfer_steps加入既有純案例模組，串為每頭188步；兩項測試先因缺介面紅後20綠，階段銜接、起終就座、移動全退齒及非有限／矛盾命令有守衛，ruff與全mypy通過。未接MCP／未完整CI／未升版提交。
- 6659 indexed-entry-sequence terminal exit0、360.87秒：196列機構／九段線路全通過，兩頭14個相鄰階段的六項姿態參數銜接一致；結果indexed-entry-sequence.json。路徑終點三關節已復位但未收隙，接續驗工作位鬆鎖與維修位收緊。總耗時超單套MCP300秒；整合需保留真實操作邊界與完整覆蓋，不能直接加長期限。
- 17872 indexed-service-study terminal exit0、34.66秒：indexed_target(3,0)及(1,1)兩候選、兩頭共四列通過；各頭三關節收隙取樣、全就座間隙、全場干涉、九段線路及134／164個別拆件樣本通過，indexed-service-study.json保存。選(3,0)前移4.637651516／抬高114.711320431mm進一步驗路徑；這只是終點研究，拆件時尚未同步線路觀察，不能稱完整流程通過。
- 02C封存完成：ab35ef0已推送；checkpoint23957、push80386、API部署15254、部署讀回36640皆terminal exit0。service-deployed.json讀回02C、11工具、七套38案例，API／Web／addon皆在監聽。
- 初始退齒研究：24774在抬高100mm卻強制腕部零角度咬合的起點出現六筆機構碰撞，wrist-raised-zero-release-rejected.json保存；零角度不是抬高後的可咬合齒位。85012改從工作位退腕齒，22取樣通過，wrist-working-release.json保存。
- 17432 terminal exit0，265.37秒：兩頭各依序退腕、退肘、退肩、抬高、轉腕、復位，共152取樣，機構與九段線路零失敗；十個相鄰階段邊界的五項姿態參數完全一致。service-entry-sequence.json與service-entry-sequence.log保存，host finally已開回正式arm-seated。這是研究，未接入正式MCP，肩肘最後仍退開2mm，亦未涵蓋承壓鏈初始鬆鎖。
- V01.0R.02C：完整scripts/ci.sh --real **88702 terminal exit0**，tmp/lab-station-route-engine/ci-service-complete.log所有hard gates green。正式MCP七套38案例、各套scene_restored與custom_property_oracle_controls／scene_preserved／exception_restores_scene／unknown_extra_code_missing_model_rejected全部true；mcp-verification.json已逐項重讀。無進行中程序。
- 878842 fresh開回arm-seated後，六承壓鏈與四導線夾讀回通過，service-restored-formal.json保存。正式場景仍是tmp/lab-station-electrode-guides-aligned/arm-seated.blend；走線通過配置是tmp/lab-station-module-configurations/cable-clearance.blend。
- ServiceProbe／WRIST_POINTS純資料與ServiceFixture分開，離線及MCP共用run_service_cases。兩頭腕部各32正常取樣；拆件130／156移動與4／8止擋；工作位兩個機構拒絕、兩個套件的線路障礙反例都通過。正式pH頭段family更新為412列研究通過值，其餘八段不變。
- ReplayCache僅重用完整不可變曲線／半徑／取樣資料，容量512、finally清理、回傳命中隔離；實體障礙照常重建。47486完整412列與未重用基準逐列相等，726.12→352.43秒；此為研究總耗時，不是单套MCP時間。正常取樣覆蓋未減；工作位反例直接驗機構前置條件。
- 反例辨識曾接受障礙尚未加入前的無關碰撞，34635真機紅→91886綠；永久守衛要求指定障礙已建立且被命中。31855工作位控制1.30秒，毛細管step12碰distal_pin、pH step21碰杯；service-working-final.json保留原因。案例資料缺模組、未知登錄、cache缺介面等紅綠詳見下方歷史。
- 可見預覽service-temperature-extracted-25.png／blend由同一通過family產生，另有本輪重建的motion-*圖；溫度探頭移出25mm圖已檢視並展示。線長與Ø6mm仍是研究假設，不能作裁線／製造規格。
- 5S：新增純案例78行、Blender維修配件182行；走線365、主fixture375、案例367，未達380警戒。AGENTS75／CLAUDE7／skill150。沒有新依賴／公開工具；GitHub MoveIt／trimesh來源、R54、LESSON、MCP與機構文件同步；既有研究交接移入下方歷史，生成證據留tmp。

### Open failures

- 固定取樣不是連續掃掠、任意雙頭組合、材料／拉力或負載資格。当前腕部案例涵蓋退開位置上的旋轉及復位，完整起始軸向退齒路徑仍需補入順序操作驗證。
- 個別拆卸路徑以removed前置條件檢查，尚非完整依序拆卸／重裝。基座／LCD、電路與接口、載荷及實體試印未完成。幫浦／壓力／pH前端／供電板型號與線管外徑已詢問未答，不阻擋機構後續工作。
- Starlette TestClient偏好httpx2的警告仍待隔離環境相容性驗證；先前只有dry-run，未安装或修改依賴，不以隱藏警告代替修復。

### Next step

- **目前live：17505完整scripts/ci.sh --real**，ci-transfer-complete.log；source／環境凍結，不啟動第二個Blender工作，輪詢同handle至terminal。靜態86162、兩套正式入口95560、預檢API49447與canonical目錄43830已terminal，不要重跑。完整CI通過後逐項讀engine-verification／mcp-verification九套42案例與恢復控制、開回正式arm-seated讀回六就座鏈，然後5S／升版CHANGELOG／提交checkpoint／推送／最終API部署與版本讀回。全工作站仍ACTIVE，完整順序拆裝未完成。
- 保留全工作站目標。下一工程項目是按真實先後次序的拆卸／重裝與初始軸向退齒取樣，再處理取樣間隙的保守界限及真實接口；沿用資料／共用執行器，不重寫逐版測試。


### V01.0R.02C 整合研究交接（封存前）


### Verified facts

- **目前live：完整scripts/ci.sh --real session88702**，日誌tmp/lab-station-route-engine/ci-service-complete.log；必須輪詢同handle至terminal。source／環境凍結，不啟動第二個Blender工作。70643 API預檢部署terminal exit0，health connected，正式MCP list_verification_suites已讀回七套38案例。版本仍02B，這是驗證前載入、不是完成封存；下一步待完整CI，若失敗先確認工作排空再修復。

- 新SERVICE_CASES／WRIST_POINTS與ServiceFixture已接共用run_service_cases、離線run及run_registered，目錄成為七套38案例，公開工具仍11項。資料矩陣先因缺模組紅後18綠；登錄先Unknown suite紅。43086兩套首次真機terminal exit0：腕部123.89秒／3案例、拆件274.98秒／5案例，均小於300秒；service-registered.json保存，正式MOTION_FAMILIES已換成完整412研究通過的新pH曲線，其他八段不變。
- 34635反例辨識先紅：注入障礙前的無關碰撞被誤當blocked通過。要求自己的blocker存在且被命中；91886同反例綠，共用run_service_cases永久先跑辨識守衛。工作位反例改直接verify_clamps機構阻擋，不跑該非法姿態上的額外走線；正常286移動／12止擋覆蓋不減。31855 terminal exit0、1.30秒，兩頭分別step12碰distal_pin、step21碰杯，service-working-final.json；整套最新時間仍待真機CI，不能以274.98秒宣稱最終版本時間。
- 2189 scripts/ci.sh terminal exit0，ci-service-static.log：T1／T2全部通過；41focused、全mypy與ruff通過。T3尚未跑，不作完整交付證據。新增兩模組依責任分為純案例資料與Blender維修配件，未增加外部依賴；建前重讀MoveIt GitHub，09-references記錄來源。LESSON／13使用規格／R54／11MCP文件同步，正式部署與完整CI待執行。

- 正式ReplayCache加入既有lab_cable_routes（365行），只保存完整不可變輸入的sample／chain／self／pair，有界512、每個context finally清除；candidate_hit回傳命中deepcopy，實體obstacles每姿態照常讀。validate_motion接受可選cache，舊呼叫預設不變。lab_cable_motion_checks共用真機入口新增參數／線徑／誤差敏感度、容量、正常／例外清理、跨context隔離與移動實體clear→blocked→clear控制；cache-controls-red.log先因缺介面紅，3253／31541／44981正反例exit0。55相關單元、全專案mypy、ruff通過，尚未完整CI。
- 47486正式介面完整重播terminal exit0：service-cable-cached.json的412列與原service-cable-study.json逐列完全相同，62motion／64wrist／286clamp、各頭結果相同；耗時352.43秒對726.12秒，減51.46%。service-cache-equivalence.json保存比較，仍超MCP300秒單套期限。後續須依實際操作邊界（既有motion、腕部調整、單頭拆件）建立可重用Scenario與各套完整負控制，不能減取樣或只增加期限。正式families尚未更換，MCP新增維修尚未接線；host finally已開回arm-seated，無進行中程序。

- 33443直接monotonic計時terminal exit0：8個九段拆蓋樣本11.19秒，sample_path72／sample_chain48／self72／pair216，只有9組boundary。13728同8樣本局部lru重用研究terminal exit0：4.44秒，純曲線取樣9／串接6／self9／pair27；實體first_hit仍72次、障礙重建8次，兩次全零hit。service-replay-timing.json與service-replay-reuse.json保留原始計數。快取僅在研究patch上下文內、有界512、完整參數key、回傳deepcopy；不是正式實作／完整412等價性／負控制證據，不能外推已符合300秒。host finally已開回正式場景，無進行中程序。下一步正式窄介面先驗key變動、負碰撞、作用域與回傳隔離，再重播完整412。

- 39677預覽terminal exit0：由通過的溫度探頭移出25mm資料重建姿態，重新求九段並驗證零hit後產出service-temperature-extracted-25.png／blend；PNG已實際檢視，主場景開回arm-seated。80882短段cProfile量測terminal exit0，8個完整九段樣本，service-replay-profile.prof／txt／log；可見重複sample_path／sample_chain及self／pair查詢，但含socket／thread活動與異常遞迴計數，不拿累積時間當精確耗時占比。後續用直接計數與monotonic計時確認，再做局部重用與等價性反例；無進行中程序。

- 62253九段整合研究terminal exit0，726.12秒：62動作＋64腕部＋286拆裝共412列，九段全經validate_motion，零碰撞／不可求解；service-cable-integrated.log及service-cable-study.json已核對完整數量、分段與四組passed。新pH family保持170mm，其餘八段不變；研究超過MCP300秒期限，不能直接接成一套或加長期限，須量測改善重複計算。正式MOTION_FAMILIES尚未更換。

- 5566細化搜尋terminal exit0，23.08秒：79個可定長候選經8個關鍵場景筛選，78個拒絕、1個保留；仍170mm，handles=(16.735425442991854,36.82519863370539,32.582306825290274,35.333156374931896)，side=1。43705針對變更線完整重播terminal exit0：62動作＋64腕部＋286拆裝共412列，零失敗，229.35秒；service-family-replay.json。這是變更線對完整prefix及所有其他線／實體的檢查，尚須九段整合。

- 57578候選研究terminal exit0：維持pH頭段170mm，搜尋前5個候選有2個端點碰撞、3個在抽出25mm處淨空且對85組既有／拆卸端點可求定長；service-family-discovery-first-rejected.json。這只證明端點碰撞與定長可行，尚非全姿態淨空，不改正式MOTION_FAMILIES。
- 83945候選重播terminal exit0但三組全被淘汰：候選0／1於pH升40／90mm碰溫度線，候選2通過62動作及64腕部取樣，但溫度探頭側移10mm碰pH線；共319列／201.41秒。service-family-replay-first-rejected.json保留三組完整參數、失敗姿態與距離；碰撞餘量未放寬，正式MOTION_FAMILIES未變。

- 維修觀察介面：verify_clamps增加可選observe(label, moving_names, removed_names, signed_step_mm)，使用不可變名稱tuple且在該步幾何通過後呼叫。79342先因缺observe紅，35473綠；78356永久單頭真機入口綠，核對130／156移動觀察共286，另12個止擋合計298；非法頭部與觀察者在step1拋錯後的完整變換還原均通過。ruff／mypy及21文件／預算守衛綠，check模組378行，後續擴充需按責任拆分，不能壓行。
- 線束耦合研究29864 terminal exit0但幾何資格未全過：毛細管130移動取樣通過；pH probe_-7側移19mm時pH_temp/0/head既有family不可求定長，總176樣本／288.82秒，service-cable-study-original-failure.json保留。只有退出碼不能作通過證據。每步仍使用同一fit_family／validate_motion與removed障礙排除，沒有放寬碰撞。

- 02B後續單頭維修：verify_clamps新增可選labels，保留無參數雙頭行為，空／重複／未知頭部拒絕。service-clamp-red.log先因缺labels失敗（66bba8）；24031研究綠，88220共用真機入口綠：capillary134、pH164，共298個裝配／止擋樣本，另一頭保持工作位且原始變換最後完全恢復。永久verify_single_head_service加入既有lab_electrode_readback_real，由配置驗證呼叫；沒有新模組／依賴，尚未完整CI／升版／提交或接入MCP維修套件。
- 研究中直接比較移回後matrix_world暴露至多1.49e-8的浮點差異（78745）；幾何恢復採1e-7矩陣容差，另一頭仍要求完全不變，外層preserve_current_scene後原始變換欄位要求完全相等。兩個正例通過；工作位capillary螺栓在step12撞distal_pin，pH探頭在step21撞杯，不能統稱杯內碰撞。single-head-service.json／single-head-service-gate.log保存實際原因。ruff／mypy及21項文件／預算守衛通過；無進行中程序，正式arm-seated已開回。
- 02B封存後確認：ecc434b已推送；checkpoint56771 C1–C5通過，API82377部署exit0，wrist-deployed.json確認02B、11工具、五套30案例與62姿態scope。

- 依賴警告只讀盤點：目前FastAPI0.135.3／Starlette1.3.1／httpx0.28.1，httpx2未安裝；官方https://starlette.dev/testclient/與https://github.com/pydantic/httpx2確認新TestClient偏好httpx2。31649 dry-run terminal exit0，httpx2-dry-run.json／log顯示候選2.13.1會安裝httpx2／httpcore2／truststore並更新idna到3.20，未實際安裝或修改pyproject。需本輪封存後在隔離環境驗證相容性，不以隱藏警告代替修復；目前回歸環境保持不變。

- V01.0R.02B：完整CI94709 terminal exit0，ci-wrist-state.log所有hard gates green；正式MCP五套30案例與custom_property_oracle_controls／scene_preserved／exception_restores_scene／三拒絕控制全true，mcp-verification.json已重讀。97012另以fresh命令開回正式arm-seated並讀回六承壓鏈與4導線夾通過，wrist-restored-formal.json留證；無進行中真機程序。
- 32 focused服務／MCP adapter／HTTP／DCC測試通過（64755）；附Starlette TestClient使用httpx的既有套件棄用警告，功能未失敗，後續相容性盤點仍需留意。97115維修預覽exit0，两頭service-wrist-{head}-final PNG／blend已產出，pH圖已實際檢視，正式arm-seated已重新開回。

- 02A後續維修研究發現既有場景恢復漏掉head.tip_release_mm，且原旁證也採同一窄清單。98487真機負對照exit1：0.321變成2.0，wrist-state-red.json／log；25592旁證敏感度負對照exit1，新增巢狀屬性未被偵測（property-oracle-red.json）。不能把02A舊旁證當完整自訂屬性恢復證據。
- preserve_current_scene補tip_release_mm；獨立SNAPSHOT改取所有物件自訂屬性，明確轉換群組／陣列，未知型別失敗。MCP驗證入口加入新增／巢狀變動的旁證控制、capillary非預設0.321與pH原本缺該屬性的情境，例外路徑也改腕部狀態。3271 exit0：0.321完整還原且新增／巢狀控制通過；ruff及兩檔mypy通過；完整CI及版本結果見上。
- 50610維修研究terminal exit0：單頭抬100mm，另一頭留工作位；各21個退齒旋轉位置＋11個軸向復位，共64姿態。沿用02A九段family，verify_pose與走線replay皆零碰撞，service-wrist-study.json／log，145.39秒；已恢復正式arm-seated。此研究尚未進MCP，也不涵蓋拆蓋／取探頭／重新鎖緊或连续掃掠。


- 5S：沿用恢復模組362行及獨立MCP檢查器159行，無新生產模組／依賴／公開工具；AGENTS75／CLAUDE7／skill150行。02A封存資料已移至下方歷史，修正現行交接的舊「無CI執行中」敘述；LESSON與MCP契約同步，生成證據留tmp；22140封存前文件／版本／預算22項守衛通過。

### Open failures

- 62離散姿態的完整三線已通過完整CI與正式MCP。取樣間連續掃掠、任意雙頭組合、實體接頭、材料／拉力未驗。Ø6mm、底座200／跨肘150／頭段220或170mm僅研究假設。
- 雙頭同抬拆蓋碰撞尚在；一次一頭維修研究需整合共用情境。基座／LCD、電路、載荷、物理試印未完成。已詢問幫浦、壓力感測器、pH／供電板型號及線管外徑，未答；不阻擋機構驗證。

### Next step

- 效能前置只讀查找：[trimesh caching.py](https://github.com/mikedh/trimesh/blob/main/trimesh/caching.py)以資料身份變化使快取失效。若412列整合超過既有MCP300秒期限，先量測sample_chain／nonlocal_self_hit／pair_hit的重複運算，評估每次suite限定生命週期、以完整不可變曲線／線徑／取樣資料作key的重用；實體場景碰撞不可只以物件名稱快取。尚未改演算法或引入依賴，須先紅綠敏感度與等價性證據，不能降低取樣或直接加長期限。

- 新維修模組前已查閱 [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor)：共同場景介面串接相依階段。採用其明確階段狀態的思路，沿用本專案Scenario／幾何檢查，不新增ROS依賴。verify_clamps目前298個裝配／止擋取樣是兩頭合計；拆件的moving／removed集合需成為可重用資料，並驗證前置條件、單頭隔離與失敗恢復。此為設計接手，尚未實作或取得完整維修資格。

- 共用MCP維修登錄已接線；下一步API載入新目錄後完整scripts/ci.sh --real，核對七套38案例、每套300秒與正常／例外還原，接著更新VERSION／CHANGELOG並checkpoint提交部署；幾何單頭選擇、286個觀察及例外還原入口已通過focused。不要再用inspect.getsource改写函式。94709／97012／88220均已terminal，不重跑或輪詢舊handle；新完整CI待本輪功能整合。

- 下一工程項目為取樣間隙保守界限、單頭維修與真實接口；保留全工作站目標。關節退齒／調整／重新鎖定搭配線束亦需完整操作驗證；62線路姿態不代表這些操作已全部取得資格。
- 正式場景tmp/lab-station-electrode-guides-aligned/arm-seated.blend；重測走線開tmp/lab-station-route-engine/motion-lift-pH_temp-+000-000.blend。證據與六組動畫在tmp/lab-station-route-engine/。
