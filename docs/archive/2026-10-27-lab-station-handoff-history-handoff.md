# 封存當時的交接

[回目錄](2026-10-27-lab-station-handoff-history.md)

# 工作站任務交接歷史（2026-10-27 封存）

以下為任務16原交接與逐輪驗證紀錄，僅修正搬移後的相對連結以維持原指向。「目前」「下一步」與handle均保留當時語境；現況只讀 [任務索引](../tasks/00_INDEX.md)。

## Hand-off

核心模型／MCP／切片與 Ollama 對話已依使用者授權分流；結果及待辦見任務索引最新交接。

工作站的共用交付入口改為 [models/lab-station](../../models/lab-station/README.md)；規格v1匯入保留v78幾何的v80切片交付，不重新建立模型。現行驗證結果與未解除事項以[任務索引](../tasks/00_INDEX.md)的最新交接為準；下列舊日期事實屬歷史脈絡，不能用來選回舊版或重做已完成的合併。

### Verified facts

- 2026-10-20 本輪（未提交，版本仍 02H）：Blender 原本沒開，以 `launchctl kickstart gui/$(id -u)/com.blender-mcp.blender` 拉起，addon socket 於 10 秒內可連；API 由 adapter 在第一個真實指令時自動重撥。T1/T2 於未提交工作樹 exit 0（scratchpad `ci-t1t2.log`、`ci-t1t2-final.log`）。
- 整輪 `--real` 第一次（21:24）停在「installed LaunchAgents match this checkout」：三個 `/tmp/blender-mcp-{api.err,web.log,web.err}` 被 macOS 回收，服務行程仍握著已 unlink 的 inode（`lsof -p 43207/43178`），plist 與模板相同。`scripts/check_installed_plists.py` 改為對 `StandardOutPath`／`StandardErrorPath` 只要求目錄存在；測試先紅後綠（10 條），真機閘門 OK。教訓已入 LESSONS 最上段。
- 第二次（21:28）停在「chat path」：Ollama server log `21:35:17 | 500 | 5m0s | ::1 | POST /api/chat` 證明是排隊 300 秒後 adapter 逾時，httpx ReadTimeout 訊息為空而被印成「Ollama unreachable」。同時段 pi5（100.72.68.50）送 6m39s／4m3s 的 `/v1/chat/completions`，本機 embed worker 60 筆 `/api/embed` 全 503。修法：`src/adapters/llm/ollama_adapter.py` 逾時翻成「did not answer within Ns（排隊或載入中）」並新增 `base_url` 屬性；`scripts/verify/mcp_verify_chat.py` PRECHECK 以 factory 同源的模型／端點送 `num_predict=1` 探針，`wait_for_ollama` 有界心跳等待（預設 600 s，每次 60 s，間隔 15 s，`CHAT_GATE_OLLAMA_BUDGET_S` 可調），逾預算以 precondition 訊息失敗；單元測試 7 條含接線證明。單跑實證：9 次探針無回應後以新訊息 exit 1（scratchpad `chat-gate.log`）。
- 使用者指示後，SSH 進 pi5 停掉送長對話的 Docker 容器 `masvis-phase2-agent`（映像 masvis-hermes-agent:ssh，程序 `hermes gateway run`）；到本機 11434 的連線歸零，一字探針從無回應變 6.9 s 回 200。回復指令：`ssh pi5 docker start masvis-phase2-agent`。`masvis-chat-agent` 容器與 `hermes-agent.service` 未動。
- 第三次整輪（21:58–22:08）：T1/T2、plist、REST、MCP、chat、print readiness、batch、lab fit／lift／clamp 全 PASS；停在 `lab station arm parts`：cap 下／上臂退化 3、cap 下臂相交 2，與 2026-10-03 數字相同（`tmp/ci-logs/20261020-220801-lab-station-arm-parts-same-scene.log`），證明未提交的共用修復沒有觸及舊 V10 產生器。已派研究 agent 追 `connect_serrated_joint`→`build_shoulder`→`finish_arm`→`apply_transform` 各階段（簡報在 scratchpad `briefing-v10-arm.md`）。
- V10 手臂根因（agent 研究，指揮官親驗來源行與 log）：第一個出缺陷的階段是 `connect_serrated_joint` 的齒盤 UNION（`tmp/lab-station-route-engine/v10-arm-stages.json`，修前零面積 36/18/18、CGAL 自交 163/74/70）。三個觸發幾何：齒盤內環 2.75 貼著 2.7 bore、肩座 cutter 端蓋正好落在 hub 面（偏 9.5）、48 邊形與齒盤 1.875° 徑向格相位對齊；加上精確布林輸出的共線頂點鏈被 BEAUTY 三角化跨鏈連線留下約 1e-9 m 薄片（`v10-arm-chain-fixture-scan.json`：46 個鏈 ngon 中 14 個 BEAUTY 失敗、CDT 0 個），擺到 3 m 外以 float32 存放即成零面積與自交（placed 模擬與 CI 數字一致，屬推論佐證）。修法：`scripts/lab_station_arm.py` 布林改序（頸→肩座穿透頸部 [5.0,34.5]→hub 回填至 9.5→齒盤芯 2.0 mm＋相位 π/192 UNION→bore 一次 DIFFERENCE→頭座）、`finish_link`＝CDT `triangulate_faces` 後走共用 `finish_arm`；`model_lab_station.py` 上下臂改用 `finish_link`。證據：serrated 控制修前 RED `tmp/ci-logs/20261020-222541-serrated-joint-control-RED.log`、修後 GREEN `…-230332-…GREEN-v2.log`；手臂兩契約 `tmp/ci-logs/20261021-073454-lab_station_arms-final.log`、`…-073455-lab_station_arms_right-final.log` 皆 forbidden=[]（親驗）；六件手臂 host CGAL 全過（`v10-arm-defects-final.json`）；lab_simple 83 mesh CGAL 全過（`…-230346-lab-simple-verify-real.log`）。

- 完整CI28435已於8ec3ed terminal exit1；T1/T2全部PASS，T3到lab fit／lift／clamp及REST/MCP/chat/readiness/batch全PASS，於舊V10 arm readiness fail-fast。b300eb獨立idle_readback確認Blender沒有未完成工作。cap下／上臂合計3退化、cap下臂2相交，未截斷；trace為tmp/ci-logs/20261003-225549-lab-station-arm-parts-same-scene.log。新saved-surface閘門與後段其他產生器尚未執行，不宣稱整輪通過。
- f8e62a舊V10六件arm副本試refine均返回、零退化／無splitlink，但CGAL仍caplower3／capupper7／pHlower6對自交；v10-arm-refinement.json及-summary.json保存，不採用為修復。下一步追最後finish／apply_transform及匯出階段；正式arm-seated已恢復，無live工作。pip check 1782c0通過。
- SWIG警告已查官方上游swig/swig#2881，屬舊SWIG型別__module__metadata，修於SWIG4.4；目前CGAL最新wheel仍有警告。未將它混同幾何缺陷，亦未全域關閉warnings；來源與結果需再處理。

- 本輪來源修復：取消lab_electrode_module的上臂／平台預挖螺母孔，electrode_joint_teeth在body與齒盤UNION後才一次DIFFERENCE共用孔。pH平台單孔候選c7f428最終4970面零退化／自交，原1588→2118→7648缺陷不再出現；完整build-preserved先於4723da成功。轉換逐階51f1a4证明兩operand到毫米後皆零自交、solver輸出已壞；EXACT self/hole與MANIFOLD比較均失敗，解析定位亦未單獨解決，未採用這些solver／定位候選。
- 3972fc獨立確認下臂862面在1000倍縮放前0自交、縮放後17、往返19；改joint_boolean內部尺度1024及逆尺度1/1024，維持公尺輸出。永久不相交DIFFERENCE保留四面體座標控制c942ed先RED、36e0a6 GREEN。新建後兩lower與pHhead無自交，只剩caphead4與舊LCD4。
- 精確軸向圓柱候選badc86：83網格只剩舊LCD自交；將add_cylinder的浮點90度旋轉改成座標排列與符號翻轉。永久三軸平面／輪廓控制db7a22先RED、d30e47 GREEN；LCD背殼用原來源AST段重建4837d2為5902面、零退化／自交。沒有改尺寸／公差或求解器。共用變更仍需全部產生器回歸，未發布。
- 保存模型readback 1f4a4b／7335be：兩頭local、8.6mm forearm stack、平台144樣本、兩腕各48射線、四導線夾、八mesh壓扁反例皆通過。精確軸向候選633767亦通過，正式arm-seated已finally恢復。83mesh包含所有場景mesh且無hidden，3f8dc6核對名單完全相等。
- 永久獨立驗證src/verification/mesh_integrity：有限／非零三角／有向edge／頂點link守衛後，CGAL轉換面數及逐三角座標Counter保真，再判self intersection；不做repair或split。新14單元先缺module RED（3e6bac）、實作後GREEN（ad4fd8）；含相交closed shells、開面、反向面、退化、非有限／錯index／unused、夾點及漏面／座標漂移反例。verify_closed_surfaces已接verify_generated_triangles，遍歷所有場景mesh（含hidden），bdf4ff正確拒絕舊正式7件。非全機solid nesting／承載認證。
- pyproject dev新增cgal>=6.0.1,<6.1；14940正式環境安裝6.0.1.post202410241521及numpy2.4.6，pip index確認目前最新。21聚焦測試GREEN、全mypy於f2d349通過；SWIG有7個上游__module__ metadata DeprecationWarning，未隱藏。準備完整CI，版本仍02H。

- 共用表面保留候選（未提交）：finish_arm移至blender_mesh_primitives，原lab_station_arm以明確re-export保留相容；封閉／有限／頂點流形／非退化三角面只重算面向，不做距離清理。zero_area_triangle共用；既有收尾fallback仍保留，並非完整自交認證。原readback的三角檢查／修整控制搬至mesh_refinement_verify_real，加入短邊六情境（兩側×local/baked/repeat）逐面座標multiset、正體積、有向邊檢查；ec4985舊來源RED，8edc4a及44e9f6新來源GREEN。原四修整控制仍通過，SSOT七測試通過，ruff通過，搬移前及搬移後（79dd2e）全mypy通過。來源行數primitive308／arm348／共用測試174／主fixture379；原檢查搬移後明確import，無重複副本。
- 3a2449從動桿八對照：既有流程兩側link/bake各20對自交，保留流程各0，皆封閉／正體積／面向一致。新來源完整建構27794／76385／5091／65465皆於S_pH_temp_platform最後refine失敗；保存preserved-build/failed.blend並finally恢復正式arm-seated。922fbb定位真實移除距離1.117587e-8m超1e-8，KDTree與暴力最近點一致，門檻未放寬。一次研究命令因引用路徑、一次字串組裝錯誤未進入建構，後已修正重跑；不是模型證據。
- 平台清理研究：精確重合焊接264→20退化，單輪翻邊剩6；0／1e-10／1e-9m候選均未通過，1e-8m超預算。find_doubles映射358筆中19筆超限、無目標鏈；濾除超限映射仍未修成。十輪上限候選於第7輪零退化，但825a50獨立CGAL仍420對自交，故拒用；platform-degenerate-repeated.json及platform-repeated-stage-intersections.json保存，沒有把重複翻邊寫入正式來源。
- aa7606新來源未完成場景八件CGAL保真讀回：兩follower各862面／零自交，cap平台6064面／零自交，pH上臂9462面／零自交；cap上臂4對、兩lower各23對、pH平台1596對。來源50階段0bf9a0進一步定位：pH平台base_final1588面、齒座DIFFERENCE後2118面、齒盘挖孔後3480面均零退化／自交，最後joint_UNION產生7648面／264退化／1596對自交，finish回退保留缺陷。platform-source-results.json保留4個中間轉換保真失敗error，不省略當作通過。下一步修改這個UNION來源；完整重建／CI尚未通過，02H仍為正式版本。

- 七受限清理候選：0／1e-10／1e-9／1e-8／1e-7／1e-6m合點均零自交、零退化、封閉且無頂點link分裂；1e-5m產生16對自交。無合點保留862面，形狀座標零變化；315e22獨立讀回七者皆單體、正體積、面向一致，最大原頂點至候選頂點距離在1e-5m候選達9.38156e-6m。follower-cleanup-results.json及follower-cleanup-shape-results.json保存；不以換容差代替根因修復。第一次形狀檢查因隔離環境缺scipy未完成，改以直接圖走訪算連通成分後通過，沒有安裝新依賴。正式來源／模型未改，下一步驗證保留原表面候選在bake／鏡射後仍有效，並补永久回歸。

- b61ed7來源link分階段：初柱零自交，兩UNION中間53／12對，但兩DIFFERENCE後862面零自交；finish後814面20對。27a32a用inspect.getsource在獨立namespace插入觀測，triangulate862／0，remove_doubles(dist1e-5m)814／16，dissolve_degenerate814／20，cleanup及最後814／20。CGAL每階段面數及座標multiset保真；follower-stages.json、follower-stage-intersections.json保存。正式來源／模型未改，wrapper finally還原及臨時物件移除。根因已限縮清理合點與退化整理，非最終布林；尚須候選修復及平台／LCD另查。

- 19964全141世界網格CGAL診斷副本分頂點link，面數與逐三角座標multiset全部相等，12份仍自交，cgal-pairs.json存實際面對。81330正式場景read-only匯出83局部mesh，再共用inspect檢查：LCD背殼4對，兩follower各20，caplower17／pHlower20，capplatform12／pHplatform34；平台各需分一夾點但不移座標。cgal-local-pairs.json與local-meshes-cgal.json保存。264e82定位follower自交側面x約-0.2mm，局部座標差約1e-9m；不是僅世界變換問題。下一步追link布林與finish階段，正式來源／模型未改，無live工作。

- f98376全141網格頂點link獨立稽核：只有四平台pose在頂點137出現兩獨立環，其他link通過；原始邊全部2鄰面、無重複頂點／面，故邊流形不足以驗頂點流形。vertex-link-audit.json保存。9efb50研究副本依面環複製一頂點，逐面座標完全不變，CGAL面數完整6242／6690，但四者皆自交；cgal-split-link-study.json保存。沒有修改正式網格或來源，無live工作。下一步自交面對與來源定位，分裂拓樸只是診斷，不是幾何修復。

- 02H51844ce推送／checkpoint31656／部署20445及d93c9f正式讀回皆exit0，httpx2-deployed.json為02H／11工具／11套46案例及connected。
- CGAL官方文件與官方SWIG GitHub已查，優先重用自交檢查。43577隔離安裝arm64 wheel cgal6.0.1.post202410241521；18116盒體、相交雙component、分離雙component三控制通過。81745檢查141份世界mesh，10份標自交，涉及LCD背殼／兩follower／兩lower／pH平台。但367af8核對發現兩平台各兩pose共4份轉換後面數少4（6242→6238、6690→6686），需先查轉換保真。cgal-controls.json／cgal-all.json保存；未改正式來源／模型，無live工作。自交報告尚非完整資格。

- 02G 0260588已推送及部署；61266 checkpoint全綠，46323正式讀回02G／11工具／11套46案例及connected，upper-deployed.json保存。02H補pyproject dev httpx2>=2.13.1,<3；7349安裝2.13.1／httpcore2同版／truststore0.10.4並升idna3.11至3.20。6676d5 pip check及warnings-as-errors載入無警告，3943本機CI exit0、T1/T2全綠；未重跑真機，模型未改。無live工作。

- V01.0R.02G：最終修整邊界擴至兩上臂，沿用共用refine_closed_mesh；永久局部三角守衛由六件擴至八件，各含壓扁負對照。舊上臂先RED，來源修復重建後GREEN，未放寬位移預算。
- 完整CI27464 exit0，ci-upper-refined.log全hard gates green；本輪MCP十一套46案例、場景還原及五全域控制全通過。正式場景八mesh及反例、六就座鏈／四導線夾fresh readback通過，upper-restored-formal.json保存。
- 局部守衛先於世界變換的研究匯出，19移動件／141網格／1520配對、無排除；正反向三裕量共9120 clear，六中途薄障礙blocked。僅拆卸純平移研究，非任意動作或負載資格。
- 隔離httpx2 2.13.1完整headless1166及pip check通過，正式依賴未改。5S將逐輪紀錄搬入歷史；沿用現有模組，無新增生產依賴，驗證檔仍低於380行。無live工作；準備02G提交／checkpoint／部署。

### Open failures

- 固定取樣尚非連續掃掠、任意雙頭組合、螺紋／工具／手部空間、移出件支撐或材料／負載資格。
- 基座／LCD、電路與接口、載荷及實體試印未完成。幫浦／壓力／pH前端／供電板型號及線管外徑已詢問未答，不阻擋機構後續研究。
- TestClient警告已由02H明確dev依賴及實際載入／完整本機CI驗證修復。
- 同 class 殘留（2026-10-21）：電極模組 `lab_station_joints.py` 的齒盤 UNION 後仍有 7–28 個零面積三角，目前由共用 `finish_arm` 的合點路徑清掉並通過全場景 CGAL 閘門；若把共用 `finish_arm` 改成 CDT，`S_capillary_upper` 在 pocket 布林後出現 3 開邊（`tmp/lab-station-route-engine/v10-arm-electrode-trace-*.json`），所以 CDT 只接在 V10 的 `finish_link`。LCD `add_screen_ears` 也是 bore 後再 UNION 齒盤的同 class，目前綠、未動。
- 共用主機 Ollama 與 pi5／embed worker 無 QoS：對話閘門現在會等並說真話，但不解決衝突本身；pi5 的 `masvis-phase2-agent` 容器仍停著（回復：`ssh pi5 docker start masvis-phase2-agent`）。
- 第四輪整輪 CI（2026-10-21 07:38–08:50）前 21 閘門全綠（含左右手臂、lab_simple 的 CGAL 全場景與新控制），停在「registered verification through MCP」：API 回「Blender is unavailable」，但 `sample` 顯示 Blender 主執行緒只是忙，Blender 自己的時鐘顯示 finally 的還原在 08:51:21 才執行。根因：腳本逾時 300 秒只有最慢套件（274.98 秒，交接段 2026-09 紀錄）的 1.09 倍，主機 load average 達 15 時超過。單跑同閘門在 Blender 閒置時通過但耗時 1808 秒（`scratchpad/mcp-gate-solo.log`）。修法：`VERIFICATION_TIMEOUT_S = 5 × 275`，MCP 工具與閘門客戶端逾時各加 30 秒推導，`tests/unit/verification/test_verification_deadline_derivation.py` 先紅後綠（含工具真的帶到該值的接線證明），閘門逐套印耗時並寫進 `mcp-verification.json`。API 已預檢重啟載入新常數，版本仍 02H。
- 第五輪整輪 CI（2026-10-21 09:30–10:45）：MCP 閘門在新逾時下 PASS，逐套耗時（主機負載下）最慢 electrode-cycle-pH_temp 289.7 秒、11 套合計 1773.8 秒（`mcp-verification.json` 的 suite_elapsed_s），證明舊 300 秒只差 10 秒。停在「rotary lift concept motion」：產生器自己的檢查回報 `LR_capillary_support_envelope_0` 退化面 3（shells 1、非流形邊 0），`tmp/ci-logs/20261021-104506-rotary-lift-concept-motion-not-print-or-load-qualification.log`。這是共用 primitive（精確軸向圓柱、共用 finish_arm）自 10/03 改動後 rotary 產生器第一次跑到，屬交接段預告的「確認共用圓柱變更對其他產生器的影響」。rotary 成員收尾改 `finish_link`（`model_lab_rotary.py:164-169`）後 `support_envelope_0` 通過，改在 `LR_capillary_mount_envelope`（`build_shoulder(..., neck_plane_mm=12)` 的 rotor）退化面 1（scratchpad `t3-tail-1.log`）；已交回研究 agent 用同一階段探針定位：那一面不在 `build_shoulder`（neck 12／13 的 rotor 六個布林階段全 0），而在 `lab_station_base.build_base_mounts` 的偏航螺栓 Z 向 bore——48 邊形在 180° 的稜線落在 y=root.y 平面、x=root.x−2.7 正好是肩部齒盤外壁四邊形的中線（齒盤偏移 4.7 − bore 半徑 2.7 ＝ 底板厚 4 的一半），solver 吐出重合頂點（LESSONS「兩個推導量剛好相等」同 class）。修法：`lab_station_base.yaw_spigot` 讓 bore 繞 Z 轉半步 `YAW_BORE_PHASE_RAD = π/48`，尺寸位置不變；`serrated_joint_verify_real` 把 area<1e-12 薄片納入失敗條件並對 rotor 加 `yaw_spigot` 階段。控制 RED `tmp/ci-logs/20261021-105544-serrated-joint-control-yaw-RED.log`（thin=1）、GREEN `…-105618-…GREEN.log`（23 階段）；rotary 閘門與左右支撐契約 exit 0（`…-105632-lab-rotary-verify-real.log`、`…-105726-…`、`…-105806-…`）；lab_simple exit 0（`…-105807-…rotaryfix.log`）；T1/T2 exit 0（`…-110727-ci-t1-t2-rotaryfix.log`）。以上 log 結尾與來源差異由指揮官親驗。尾段重跑腳本在 scratchpad `t3-tail.sh`（rotary 起 29 閘門、同 ci.sh 順序、首敗即停），最終驗收仍須一次完整不中斷的 `scripts/ci.sh --real`。先前「手部只用 Z 軸圓柱」的判斷錯了：手部經 `axis=solid.axis` 用 X／Y 軸，尾段在「hand-v3 regenerated package matches shipped」失敗（指節 3932 對 manifest 3434、掌 2856 對 2686、手指 11796 對 10302、整手 61836 對 54196；極小三角 18→64、頂點 +249）。鑑別實驗：重啟乾淨 Blender 仍 3932（排除行程／場景污染，scratchpad `t3-hands-fresh.log`）；暫換 HEAD 版 `blender_mesh_primitives.py` 重生成立刻 4/4 重現（scratchpad `swap-primitives.log`），確定是 `add_cylinder` 精確置換所致。修法：`add_cylinder(exact_axes=True)` 預設精確，`hand_geometry` 兩處明確 `exact_axes=False` 沿用已發布包的浮點旋轉；`tests/unit/scripts/test_shipped_package_cylinder_path.py` 先紅後綠。rotary 之後的 18 個閘門（rotary 三個、鉸鏈八個、章魚四個、hand-v3 契約兩個）在修法前已綠；修法後手部尾段 13 個閘門全綠（三個包 3/3 重現、REST 交付路徑、確定性探針；scratchpad `t3-hands-2.log`）。
- 第六輪完整 CI（11:51）在第三個真機閘門「MCP protocol」被 Funnel 路徑一次對端重置打掉（API log 只有 200／202），46 秒後單跑全過。`mcp_verify_real` 改為場景抽成 `_scenario`、握手期傳輸重置重試一次並印出，`tests/unit/verification/test_mcp_transport_retry.py` 三條先紅後綠。同輪把 CDT 三角化拆成 `scripts/blender_mesh_triangulation.py`（共用 primitive 380→329 行，脫離 95% 警戒），手臂與兩個控制改引新模組，SSOT 歸屬表同步；ruff／CI 同式 mypy／相關 20 條單元綠。第七輪完整 CI（11:56–12:34）前 20 閘門綠（含重試後的 MCP protocol），停在 MCP 驗證閘門：`Security: blocked code (importlib)`——API 11:46 重啟後 11:58 的三角化拆分改了驗證腳本 import 圖，API 執行時推導的腳本與啟動時快取的白名單不再逐字相同（逾時表同樣失效）。修法：新增 `scripts/check_running_api_freshness.py` 真機前置閘門（API 監聽行程的啟動時間 vs 來源 mtime），接在 ci.sh plist 閘門之後、REST 之前；單元 4 條先紅後綠，真機上先正確擋下（閘門腳本本身比 API 新）、重啟 API 後 OK。第八輪完整不中斷 CI（2026-10-21 12:39–14:12）**全綠：52 個硬閘門 PASS、exit 0**（scratchpad `ci-real-8.log`），涵蓋新加的「running API is newer than this checkout」前置閘門、左右手臂、lab_simple 的 CGAL 全場景與鋸齒關節 23 階段控制、MCP 驗證 11 套、rotary 三個、鉸鏈、章魚、三個手部包重現、REST 交付路徑與確定性探針。據此升版 V01.0R.02I、封存提交並部署。

### Next step

- 02I 已封存部署後，本任務的正式 MCP／CI 線收口；接手先讀 `docs/superpowers/specs/2026-10-21-mcp-complete-pipeline-design.md`（讓 MCP 完整的管線設計，等使用者裁決第一個實例與切片器位置後展開成任務 17）。
- 之後：電極模組與 LCD 耳片改用「穿透輸入＋一次鑽孔＋CDT」同一套做法，先寫會紅的階段控制；全機基座／LCD、真實電路接口、載荷與實體資格仍未完成；硬體型號已詢問未答，不重問。
