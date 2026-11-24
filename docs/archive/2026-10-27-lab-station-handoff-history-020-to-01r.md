# V01.0R.020 至 V01.0R.01R

[回目錄](2026-10-27-lab-station-handoff-history.md)

### V01.0R.020 接手事實（歷史）

### Verified facts

- V01.0R.020：最終完整 `scripts/ci.sh --real` 89292 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-wrist-seated/ci-wrist-seated-entry.log`）。腕收隙領域測試先缺類別紅，再 7/7 通過；十二姿態 study 51743 exit 0，focused 48918 exit 0（tmp/wrist-seated-focused.log），最後完整閘門包含新增的肩轉位保持腕部貼合。
- 現行輸出 `tmp/lab-station-electrode-wrist-seated/`。沿用原幾何與五金；腕部四接面總收隙 0.7 mm，螺母 −0.2、螺栓 +0.5、旋鈕 +0.3、整組夾頭／探頭 +0.2 mm，平台固定。十二配置共 180 狀態，查實際接面、螺栓外露量與全場障礙。未就座及另一頭擋路的反例均拒絕。
- arm-seated.blend 是两頭肩／肘／腕六組承壓鏈同時貼合；service-seated.blend 是抬高 100 mm、腕角 19.313° 的兩腕貼合，肩肘仍退開。fresh readback 最大殘差：工作 0.000130、維修 0.000094 mm。完整腕部近照 wrist-seated-detail 與先前維修圖已檢視；沒有隱藏零件。
- 絕對腕部控制由平台求軸心，螺母沿平台朝向；新控制先因共用螺栓角度使六角座相撞，修正後十二姿態與回讀循環通過。對已三關節貼合存檔執行腕部退開 2 mm、回名義間隙、重新就座，再查三關節與障礙，不累加偏移。
- 肩部 176 狀態轉位新增腕部保持貼合，每個狀態量腕部接面；另一頭固定、探頭隨臂轉。終點 fresh readback 三關節，最大殘差 0.000108 mm，擋路反例仍拒絕。Blender 已還原現行 arm-seated，restored-file-check.json 重讀六組承壓鏈。
- 首次完整 96066 T2 發現四處嵌入專案 import，於確認失敗後停止該 CI／子程序（143），只讀 20062 exit 0 確认 Blender 排空。改以 model 入口取得函式，不放寬守衛；17 focused tests 通過，89292 完整重跑全綠。失敗日誌與最終日誌均保留。
- 5S：無新模組／公開介面，wrist 幾何檢查由 closure 移到既有 motion，收隙沿用純領域規格與幾何量測。main 348、closure 361、motion 327、render 379、readback 93、driver 359 行，均低於 380 警戒。規格移除舊腕部未整合敘述並補導航，R43 與新教訓同步；生成檔只在 tmp。

### Open failures

- 全機走線、其餘肩角及連續掃掠、螺紋／彈性預緊、工具／手指空間、軟襯／卡扣保持力、底座／LCD 保持、載荷與實體列印未資格化，無現行整機製造 STL。剛體面貼合不能替代鎖緊力。
- 與參考產品仍有走線整合及關節／底座外形差距。氣管、pH 與溫度線外徑仍未回覆；Ø6 mm 僅是假設，可換夾片尚未建立。實際容器／探頭／板件尺寸、負載、材料、溫度／液體及浸入精度資料仍缺。

### Next step

- 89292 terminal exit 0，無正在執行的驗證。下一步沿臂走線與關節鬆弛空間，優先讓外觀與可操作性更接近參考；線徑未定可做明示尺寸的可換夾片／包絡，不能假定吻合實物。另續底座／LCD 工程資格與物理試片。
- 新模組先查 GitHub；前輪走線參考在 09-references.md，但要依這次新增模組實際職責查找。render 已 379 行，新增呈現前先移既有責任或合適拆分，不能壓短語意躲預算。
- closure_spec／bearing_pairs／joint_frame 現支援 tip；tip 使用平台不動框架与 6.2／7／7.8 mm 齒面半徑。take_up_offsets 連動夾頭、夾具和探頭。apply_take_up 是相對位移；verify_take_up 各樣本還原，不能累加。set_electrode_wrist_pose 可由已收隙狀態回到名義配置。
- 全機工作檔是 arm-seated；service 保留名義間隙，service-seated 只腕貼合，wrist-released 是腕退開 2 mm。杯／盤 +3.5 mm、平台浮動 2 mm、維修抬高 100 mm／19.313° 保留。真機串行且執行中不改来源；生成、反例、肩轉位各獨立 300 秒，開檔後 fresh 命令讀回，逾時先排空。

### V01.0R.01Z 接手事實（歷史）

### Verified facts

- V01.0R.01Z：完整 `scripts/ci.sh --real` 63949 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-wrist-teeth/ci-wrist-teeth-split.log`）。領域齒位方法先紅再 20/20 通過；真機涵蓋生成、動作、反例及存檔讀回。
- 現行輸出 `tmp/lab-station-electrode-wrist-teeth/`。腕部夾頭／平台內嵌半徑 8 mm、24 齒配對面，不增五金。局部齒面 20 案例；腕部 42 個退開及 42 個傾角狀態，保留全部原肩肘／拆卸／碰撞檢查。另一頭固定。
- 抬高 100 mm 的平台角度由領域模型推導：下一腕齒位相對鉛直 19.3134208°。轉角時夾頭、探頭、腕螺栓及旋鈕退開 2 mm，螺母留平台側；一般自由姿態亦退開腕部。對齒仍留 0.2 mm 名義間隙，沒有宣稱腕部就座。
- 工作／維修／退開存檔 fresh readback 通過，腕齒面間隙分別約 0.2／0.2／2.2 mm，偏差 <0.00011 mm；維修兩腕角 19.3134237°、298 夾具與 156 插銷樣本通過。肩部 176 狀態轉位、擋路拒絕及終點讀回仍通過。已檢視 service 與 wrist-teeth-detail 圖；後者暫時隱藏夾頭以展示齒面，wrist-released.blend 保留完整組件。
- 鏡射布林先因工具法向翻轉失敗，負 determinant 後翻回法向修正；兩側封閉性／正負齒位守衛通過。新增半齒／抬高後錯齒拒絕。腕部退開後原直立拆卸阻擋不再成立，保留為 released-untilted-service 正例，改以實測錯齒干涉為負例，未放寬碰撞。
- 初次完整 44078 exit 1：生成／出圖／反例合併等待 300 秒逾時。背景完成並開檔後，fresh oracle 確認排空；舊只讀等待 81703 的回呼受開檔清除，明確停止觀察程序（143）。沿用原入口將生成與反例分為串行獨立命令，各 300 秒，不增全域期限；63949 完整重跑全綠。舊失敗日誌保留。
- 5S：無新增模組／公開 DTO，維修動作從 check 移入既有 motion。main 333、check 360、closure 366、motion 292、joints 337、rig 322、driver 349、readback 74 行，低於 380 警戒；R42／規格／兩條抽象教訓同步，輸出仍留 tmp。Blender 已還原 arm-seated，另以 restored-file-check.json 查兩頭肩肘就座及腕間隙。

### Open failures

- 腕部整組收隙／就座、其他肩角與連續掃掠、螺紋及彈性預緊、工具／手指空間、軟襯／卡扣保持力、底座／LCD 保持、載荷及實體列印尚未資格化，無現行整機製造 STL。
- 與參考產品仍有走線整合及關節／底座外形差距，沒有宣稱外觀定稿。氣管、pH 與溫度線外徑未回覆；Ø6 mm 只是假設，可換夾片尚未建立。實際容器／探頭／板件尺寸、負載、材料、溫度／液體及浸入精度資料仍缺。

### Next step

- 63949 terminal exit 0，無執行中的驗證；下一步腕部承壓鏈收隙與就座。腕部負側 head、正側 platform，邏輯近肘部，但連動夾具與探頭；量齒面半徑 6.2／7／7.8 mm，不可直接沿用肩肘外圈。
- set_electrode_wrist_pose 為絕對控制，使用 tip_bolt 的 wrist_release_mm 反算原框架；尚未處理未來收隙位移，套收隙後須先 reset，不能直接再次調角。set_electrode_service_tilt 明示角度時退開 2 mm，省略才回到推導齒位的名義 0.2 mm 間隙。
- arm-seated.blend 僅肩肘就座；wrist-released.blend 為兩腕退開，wrist-teeth-detail 只是隱藏夾頭的診斷視角。杯／盤 +3.5 mm、平台浮動 2 mm 保留；維修抬高 100 mm，腕角更新為 19.313°，不可再用舊 15°。
- 真機流程串行且執行中不改來源；生成、反例、完整肩轉位各獨立 300 秒期限。開檔後另下 fresh 命令，超時先確認排空。新模組先查 GitHub，沿用 blender-mcp-studio／版本／checkpoint 流程。


### V01.0R.01Y 接手事實（歷史）

### Verified facts

- V01.0R.01Y：完整 `scripts/ci.sh --real` 80821 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-shoulder-transfer/ci-shoulder-transfer.log`）。FK 圓弧測試先缺方法失敗再 19/19 通過；獨立完整路徑 study 96665 exit 0（`tmp/shoulder-transfer-first.log`）與障礙反例通過，最終完整閘門涵蓋重建、圖片及存檔讀回。
- 現行輸出 `tmp/lab-station-electrode-shoulder-transfer/`。幾何與五金數未變：14 螺絲／14 螺母，六列印軸／卡扣。一般工作仍 `arm-seated.blend`；新增兩頭各 start／mid／end 圖，`transfer-end-capillary.blend` 與 `transfer-end-pH_temp.blend` 是單頭換位終點，另一頭保持工作位置。
- 從肘 +15°／肩原位且兩關節就座開始：肩退回收隙 15 狀態、軸向退齒 21、剛體轉 0–15° 共 16、回軸向 21、收緊 15。兩頭各 88、共 176 狀態，肘保持貼合、固定支座與另一頭矩陣不動。逐點查全場障礙、接面與插銷保持；獨立 FK 比对 tip 位置 0.001 mm，另驗探頭姿態隨臂轉動。有限取樣，不代表連續掃掠或任意肩角。
- 插入另一探頭擋路必須拒絕，`red-shoulder-transfer-blocked.json` 為 `S_capillary_upper`／`S_pH_temp_head`。新終點存檔 fresh command 讀回肩／肘與插銷，最大接面殘差 0.000108 mm，見 `transfer-file-check.json`。`shoulder-transfer.json` 保留全段階段、角度、行程。
- 已檢視毛細管中途與 pH 終點圖。額外讀回 pH 終點實際頂點：最低探頭端高於杯口 37.495 mm（`transfer-end-clearance.json`），只屬該終點；全段仍以交叉檢查為證據。Blender 已還原現行 `arm-seated.blend`。
- 5S：先查 Robotics Toolbox／PyBullet Planning（`09-references.md`），再將原 main 的整段動作移到 `lab_electrode_motion`，原 real verifier 的 fresh readback 移到 `lab_electrode_readback_real`。不複製外部碼、不引入引擎、不新增公開 DTO／傳輸；main 288、motion 232、real driver 335、readback 68 行。既有守衛保留，R41 與規格同步，舊輸出保留。

### Open failures

- 腕部齒槽／就座、其他肩角與連續掃掠、螺紋及彈性預緊、工具／手指空間、軟襯／卡扣保持力、底座／LCD 保持、載荷及實體列印尚未資格化，無現行整機製造 STL。
- 與參考產品仍有走線整合及關節／底座外形差距；本輪建立操作證據，沒有宣稱外觀定稿。
- 氣管、pH 與溫度線外徑問題未回覆，可換夾片尚未建立；Ø6 mm 仍是假設。實際容器／探頭／板件尺寸、負載、材料、溫度／液體與浸入精度資料仍缺。

### Next step

- 80821 terminal exit 0，沒有執行中的驗證；下一步腕部鎖定與就座，並維持 15° 維修傾角及目前肩部轉位路徑。物理規格未確定時先做幾何與裝配，不假定承載合格。
- `angular_target(elbow_deg, shoulder_deg)` 提供前向運動學，indexed_target 委派給它；肩轉位用整組實際矩陣繞固定支座旋轉，不能以兩端點直線插值或把頭暗中扶正代替。`verify_shoulder_transfer` finally reset 自己，另一頭保持初始矩陣；預設情境固定肘 +15°。
- `render_shoulder_transfer` 由 real readback 階段單獨呼叫，先 reset 兩頭，再按驗證回呼儲存 start／mid／end。一般 main 只生成原姿態組。`verify_saved_electrode` 依序讀肩肘就座、維修、完整轉位、終點，再還原工作檔；各 open_mainfile 後以 fresh 命令使用場景。
- 保留杯／盘 +3.5 mm、平台 2 mm 浮動、抬高 100／前傾 15° 維修。真機流程串行且執行中不改來源，逾時先排空；生成與轉位各使用獨立 300 秒期限。新模組前先查 GitHub；仍沿用 blender-mcp-studio／版本／checkpoint 流程。


### V01.0R.01X 接手事實（歷史）

### Verified facts

- V01.0R.01X：focused 88548 terminal exit 0（`tmp/shoulder-seated-focused.log`）；完整 `scripts/ci.sh --real` 51833 exit 0，所有 hard gates green（`tmp/lab-station-electrode-shoulder-seated/ci-shoulder-seated.log`）。肩部領域測試先缺類別失敗，再 6/6 通過；完整 lint／format／mypy、模型與交付回歸通過。
- 現行輸出 `tmp/lab-station-electrode-shoulder-seated/`；`arm-seated.blend` 是兩頭肩、肘同時就座，取代現行交付中的 elbow-only 檔名。`electrode-concept.blend` 仍保留名義間隙，`service.blend` 仍抬高／前傾。旧版輸出保留，不修改其證據。
- 肩固定支座，總收隙 0.7 mm。相對原間隙最終位移：螺母 −0.4、螺栓 +0.3、旋鈕 +0.1、整組前臂 −0.2 mm；螺母已包含前臂位移，不得重複疊加。沿用既有 primitive／closure／render，零件與 14 螺絲／14 螺母數量不變。
- 兩頭原四齒位及肩 +15°／肘 +15° 額外姿態，共十配置／150 肩部收隙狀態。每狀態四對接面、全場障礙及螺栓外露量通過；未就座宣稱被拒絕，證據 `red-unseated-shoulder.json`。`verify_interference` 只對肩／肘已知承壓接面允許 0.01 mm 微分離後無交叉，其他障礙沒有豁免。
- 真機入口重新讀取 `arm-seated.blend`，四組承壓鏈全部在 0.01 mm 容差內，最大絕對殘差 0.000130 mm；`seated-file-check.json` 保留每面上下界。service 讀回仍通過 298 夾具及 156 插銷取樣。整機圖與肩部近照已檢視；Blender 已還原現行 arm-seated 檔並 fresh readback 確認。
- 5S：改動沿用六個既有程式檔（domain、unit test、closure、main、render、real verifier），沒有新增模組或公開 DTO。main 372、closure 362、render 377、real verifier 360 行，皆低於 380 警戒；肩部收隙與肘部共用驗證而保留不同運動規則。R40 與規格同步。

### Open failures

- 肩齒位間完整退齒／轉位路徑、腕部齒槽／就座、螺紋及彈性預緊、工具空間、软襯／卡扣保持力、底座／LCD 保持、載荷及實體列印未資格化；無現行整機製造 STL。
- 與參考產品仍有走線整合與關節／底座外形差距；肩部就座補的是工程組裝狀態，並非外觀定稿。
- 氣管、pH 與溫度線外徑問題仍未回覆，可換夾片尚未建立；Ø6 mm 只是假設。容器／探頭／板件尺寸、負載、材料、溫度／液體與浸入精度資料仍缺。

### Next step

- 88548、51833 均 terminal exit 0，沒有執行中的驗證；下一步驗肩部兩齒位間完整閉鏈轉位，再續腕部齒槽／就座與走線。線徑未知不阻止前兩項工程驗證。
- `apply_take_up(label, travel, joint)` 仍是相對位移，不可累加；joint 只允許 shoulder／elbow。`take_up_offsets` 的肩部映射先套整個前臂，再以絕對最終偏移覆蓋螺母等鍵。固定 base 不動；肩部閉合與釋放方向相反。
- `verify_bearing_chains` 分別還原後驗肩／肘，`render_electrode_seated` 才依肩→肘兩者同時套入並查碰撞。讀回驗兩頭、兩關節；不能拿原間隙檔宣稱就座。保留杯／盤 +3.5 mm、平台 2 mm 浮動及抬高 100／前傾 15° 維修流程。
- 盤點技能／工具後沿用 blender-mcp-studio／version-management／checkpoint，無直接暴露 Blender MCP 工具，使用既有內部 verifier。新模組若需要，先查 GitHub。真機流程串行，執行期間不改來源；大型電極臂階段期限 300 秒，逾時先排空。

### V01.0R.01W 接手事實（歷史）

### Verified facts

- V01.0R.01W：最後完整 `scripts/ci.sh --real` 93636 terminal exit 0，所有 hard gates green（`tmp/lab-station-electrode-slim-wrist/ci-slim-wrist-final-retry.log`）；含重建、負對照、保存檔讀回、lint／format／mypy 及全部回歸。先前 focused 12588（薄旋鈕）、77864（平台插銷）皆 exit 0，最後完整閘門才涵蓋全部變更。
- 現行輸出 `tmp/lab-station-electrode-slim-wrist/`。腕旋鈕厚度 10→7.5 mm，承壓面不動、底厚維持 2.5 mm；兩頭 96 射線及封閉實體检查通過。固定視角 `wrist-before.png`／`wrist-detail.png` 已檢視；`wrist-comparison.json` 實測五金軸向包絡 27.3000→24.8000 mm，不代表整個夾頭寬度。
- 兩個三角平台的螺絲／螺母改為列印溝槽軸與 C 卡扣；名義五金減為 14 螺絲／14 螺母，列印軸／卡扣各 6。平台軸身 24 mm，其他 22 mm，保留肘部退齒的 2 mm 軸向浮動。46 單頭位置共 4140 被動軸樣本、11 雙頭前伸及既有齒位／就座／HMI 收折通過。
- 兩頭抬高 100 mm、腕部各前傾 15° 時，六軸共 156 個全場抽出樣本通過；另一探頭擋路、平台卡扣缺失、旋鈕外凸及底厚削薄均被拒絕。service 保存檔重新讀取：兩腕角 14.99998°、298 夾具拆裝／止擋與 156 插銷樣本通過，之後還原 `elbow-seated.blend`。
- 初次完整 36809 因大型電極臂階段 180 秒等待逾時而 exit 1，未繼續後續場景。原工作仍完成並留下負對照；確認排空後，只將該階段期限改 300 秒，最後 93636 全綠。排空時首次唯讀命令遇到開檔清除 timer，終止該等待程序後以新命令確認目前檔案；沒有重送建模或重啟 Blender。原失敗日誌保留。
- 5S：沿用六個腳本、未新增模組／公開介面；main 373、check 376、closure 319、render 357、real verifier 366 行，低於 380 警戒。出圖配置移至既有 render，負對照共用 helper；R38–R39 與規格同步，舊輸出保留。

### Open failures

- 與參考產品仍有走線整合、關節／底座外形差距；這次只收整腕部與平台軸頭，非全機外觀定稿。
- 肩部整組就座與完整轉位、腕部齒槽／就座、螺紋及彈性預緊、工具空間、軟襯／卡扣保持力、底座／LCD 保持、載荷與實體列印尚未資格化；未發布現行整機製造 STL。
- 氣管、pH 與溫度線外徑已詢問，尚未回覆；可換夾片為下一步方向，Ø6 mm 只是假設，尚未建立走線幾何。容器／探頭／板件尺寸、負载、材料、溫度及液體資訊仍缺；浸入精度未回覆。

### Next step

- 93636 terminal exit 0，無執行中的驗證；Blender 還原現行 `elbow-seated.blend`。優先沿此版設計可換走線夾片，再續肩／腕鎖定與底座／螢幕工程資格。走線 GitHub 前置查找已記 `09-references.md`；未複製程式或增加外部 CAD 依賴。
- `pose(label)` reset 所有零件後再套退齒；平台浮動軸不可換回夾死螺栓。`set_electrode_service_tilt` 設絕對 0–15°，先抬高 100 mm 再前傾；`verify_pin_service` 僅在此維修姿態宣稱全場拆卸，卡扣假設已移除。
- `electrode-concept.blend` 保留名義間隙供運動；`elbow-seated.blend` 僅肘部就座。維修檔由 `render_electrode_details` 產生，fresh addon 命令讀回。保留杯／盤 +3.5 mm，真機流程串行且執行中不改來源；逾時先排空，不能直接重跑。

### V01.0R.01V 接手事實（歷史）

### Verified facts

- V01.0R.01V：focused 16984 exit 0（`tmp/electrode-coplanar-service.log`）；最後完整 `scripts/ci.sh --real` 95639 exit 0，所有 hard gates green（`tmp/lab-station-electrode-coplanar/ci-coplanar-final.log`）。23 focused domain tests 通過；完整 lint／format／mypy／回歸通過。
- 現行輸出 `tmp/lab-station-electrode-coplanar/`；兩根前臂在同一軸向層，被動軸／卡扣繞支承層反向安裝。工作配置桿件包絡實測 24.8→8.6 mm，記錄 `stack-comparison.json`；不含上臂、旋鈕與五金，鬆開姿態另有 2 mm 退開量。未削薄桿件或增加五金。
- 毛細管夾座螺絲孔由 ±10 改 ±8 mm。兩頭抬高 100 mm 後，各自腕軸前傾 15° 才可完整拆裝；32 個 0–15° 獨立腕角、298 個拆裝／止擋取樣通過。各姿態自碰加入夾具金屬件；原 46 單頭位置、11 共同前伸、齒位／退齒／肘部就座及螢幕收折守衛保留。
- `red-forearm-stack.json`、`red-clamp-bolt-collision.json`、`red-service-untilted.json` 均拒絕，還原後通過。原同側候選因螺栓碰連桿／軸頭失敗，證據留在 `tmp/electrode-coplanar-first.log`、`tmp/electrode-coplanar-bolt-clearance.log`、`tmp/electrode-coplanar-static-red.log` 與 service／wrist study JSON。
- `electrode-concept.blend` 為原間隙基線；`elbow-seated.blend` 仍只有肘部就座；`service.blend` 為抬高／前傾拆装姿態。真機入口在新 addon 命令重新讀檔，`service-file-check.json` 兩腕角 14.99998°、298 拆裝／止擋通過，之後還原肘部就座檔。working／service 圖已檢視。
- 首次完整 CI 2415 exit 0，但額外讀檔發現 service 存檔誤加到舊版出圖分支；修正後將實際 service 讀回納入固定 real gate，最終 95639 再次全部通過，不能以第一次綠燈當該檔交付證據。
- 5S：沿用 6 個既有腳本，未新增模組／公開介面；main 377、check 365、rig 303、render 336、real verifier 367 行，均低於 380 警戒。R37、規格與五金漏驗教訓已同步；舊檔及失敗日誌保留。

### Open failures

- 與參考產品仍有腕端接頭整合、外露關節與沿臂走線的差距；此輪完成同側排列，不宣稱全機外觀定稿。
- 肩部整組就座與完整轉位、腕部齒槽／就座、螺紋與彈性預緊、工具空間、軟襯保持力、底座／LCD 保持、載荷及實體列印尚未資格化；沒有現行整機製造 STL 發布。
- 精確容器、探頭、板件、負載、材料、溫度及液體資料仍缺；15° 是粗定位，浸入深度精度未回覆。

### Next step

- focused 16984、完整 95639 均 terminal exit 0，無在跑的驗證；依使用者「仍與參考產品有差」的方向，沿用同側排列，優先收整腕端接座／軸頭與走線，且保留拆裝前傾路徑；肩部就座等工程資格仍在範圍內。
- `set_electrode_service_tilt` 在既有 tip 軸設定絕對 0–15° 腕角；先 `pose(label, 0, 100)`，再前傾。`pose(label)` 會還原所有頭部零件。`verify_service_tilt` 留在 15°，`verify_clamps` 不自行移動手臂。
- 原位探頭不應側取；抬高但未前傾也會撞被動軸頭。存檔必須由 `render_electrode_details` 的 service 分支產生，再由 fresh addon 命令讀回，不能拿舊出圖分支的同名檔代替。
- 保留杯／承液盤 +3.5 mm；肩／肘鬆開與收隙仍是相對位移，禁止累加。真機流程串行，過程中禁止改來源；建立新模組前先查 GitHub。

### V01.0R.01U 接手事實（歷史）

### Verified facts

- V01.0R.01U：focused 74702 exit 0（`tmp/electrode-shoulder-indexed.log`），完整 `scripts/ci.sh --real` 43531 exit 0，所有 hard gates green（`tmp/lab-station-electrode-shoulder-teeth/ci-shoulder-teeth.log`）。18 domain tests 先紅後綠；完整 lint／format／mypy、回歸與交付守衛通過。
- 現行输出 `tmp/lab-station-electrode-shoulder-teeth/`；`electrode-concept.blend` 保留原裝配間隙，`elbow-seated.blend` 僅肘部已就座，肩部仍保留間隙。working、shoulder-released、indexed-shoulder-raised 已檢視；上輪各輸出目錄保留。
- 肩部支座／上臂內嵌 24 齒／15°，整個前臂組沿共同軸向退開 2 mm，保持探頭、夾具、被動軸連接；固定支座與肩螺栓／旋鈕保持原位。兩頭各工作角和 +15° 肩位共 40 局部齒面、84 軸向取樣通過；新增肩 +15°／肘 +15° 姿態约後退 24.05／抬高 89.79 mm，閉鏈／避碰／肘部就座通過。
- 杯與承液盤共同右移 3.5 mm；移回杯的負對照在 1.2 mm 退開時撞溫度探頭，退開上臂卻宣稱咬合亦拒絕，還原後通過。未增加五金，仍 16 螺絲／16 螺母。
- 原 46 單頭位置、11 共同前伸、298 拆裝、2760 被動軸及肘部 120 收隙狀態保留；新增兩個肩位各 15 肘部收隙狀態，存檔重新讀取通過。這些都是有限剛體幾何取樣，不代表預緊／承載。
- 第二處齒槽布林曾破壞原有效曲面；`tmp/electrode-shoulder-topology.json` 定位切除後 141 非流形邊。細部 Boolean 改本地毫米運算並還原後，封閉性／接面／就座全通過；原失敗日誌保留，教訓回寫。
- 5S：驗證移至既有 closure／check，局部出圖移至既有 render；main 366、check 323、closure 259、render 329、joints 308 行。無新模組或公開介面；R36 對應肩部正反例與圖。舊接手事实移至本檔歷史段，進度只由索引導引。

### Open failures

- 肩部整組收隙／就座、兩肩齒位之間的完整轉位路徑、腕部齒槽離合及就座尚未完成。
- 螺紋／彈性預緊、其餘五金裝入及工具空間、探頭軟襯保持力、底座承力、LCD 保持與走線、載荷及實體列印資格未取得；沒有現行整機製造 STL 發布。
- 精確容器、探頭與板件尺寸、負載、材料、溫度及液體資料仍缺；佔位尺寸不可當固定孔依據。深度微調精度未回覆；15° 為粗定位。

### Next step

- 74702、43531 均 terminal exit 0，無執行中的驗證。下一步以固定支座與整前臂位移為基準，建立肩部收隙模型及實際接觸面量測，再驗完整肩轉位與腕齒槽。
- `pose(label)` 會先還原全部矩陣，再套用肩／肘鬆開量；一般連續姿態兩關節各退 2 mm。指定整齒姿態才用 `elbow_release=0`，肩部亦回原間隙。額外肩位透過 `indexed_target(..., shoulder_step=1)`。
- `apply_take_up` 與 `apply_shoulder_release` 都是相對位移，禁止累加當絕對姿態。舊中立檢查先 reset pose 或讀原間隙檔；就座檔不適合直接作中立基線。
- 保留杯／承液盤 +3.5 mm 配置；退齒碰杯的負對照已納入 real gate。新模組若有必要，建立前先查 GitHub；保持所有真機流程串行，等待逾時先確認原工作排空。

### V01.0R.01R–01T 接手事實（歷史）

- 01T 緊湊平台 focused 81981 exit 0：`tmp/electrode-platform-mirror-fixed.log`。輸出 `tmp/lab-station-electrode-compact-platform/`，兩平台實測 40 mm（舊 50 mm）、零非流形，144 孔周材料取樣與過寬／缺材料負對照通過，原運動／拆裝／就座讀回保留。領域偏置先紅後綠，38 domain／DCC tests 通過。首輪上臂破面，診斷 `tmp/electrode-platform-topology.json` 定位清理由 0→19 邊；保留有效三角化並讓鏡射沿用後通過。平台每步布林整理亦修復螺母座開口。未新增模組。完整 `scripts/ci.sh --real` 4805 exit 0，所有 hard gates green，日誌 `tmp/lab-station-electrode-compact-platform/ci-compact-platform.log`。

- 2026-10-03 短腕版 focused 43488 exit 0：`tmp/electrode-short-head-integrated.log`。毛細管／pH 溫度夾座中心落差由 22／44 改 20／38 mm，外角半徑 4 mm，腕盤夾蓋讓位。實際夾蓋底緣到腕軸 29／47 mm，過長接頭負對照拒絕；46 單頭位置、11 共同前伸、298 拆裝、2760 止擋與就座存檔重讀通過。working／extended／clamp-detail 已檢視。38 domain／DCC tests 與四檔 lint／format／mypy 通過。初期 18 mm 毛細管撞旋鈕，36 mm pH 在共同前伸撞另一夾蓋，均未採用；各輪失敗日誌保留。上一輪因執行中修改來源造成讀回 import 不同步，固定来源後本輪重驗通過；之後完整驗證期間不得改碼。
- 前輪未完成的肩部退齒 helpers／泛化改名已從生產來源移除；原工作差異保存在 `tmp/shoulder-and-short-head-wip.patch`，避免未接入驗證的試作混入此輪。此為當時未完成試作；本輪肩部及杯座由現行模組實作並重新驗證。

- 現行候選輸出在 `tmp/lab-station-electrode-shoulder-teeth/`（01U）；前版 `tmp/lab-station-electrode-compact-platform/`（01T）保留；上輪 `tmp/lab-station-electrode-short-head/` 與更早 `tmp/lab-station-electrode-seated/` 保留。`electrode-concept.blend` 是原間隙的運動基線，`elbow-seated.blend` 是四對承壓面同時就座的檔案。已檢視 `elbow-seated.png` 並重讀就座檔量測通過。
- 肘部名義收隙行程 0.7 mm：螺母先入座、螺栓頭接觸旋鈕、旋鈕接觸下臂，再合齒。八個整齒位配置各 15 個狀態，共 120 個；每步射線查齒面三半徑各 192 角點和三平面各 12 角點，並查障礙與螺栓外露。這是剛體就座，未證明預緊力。
- 修復齒面近似不匹配：原實測間隙約 0.13–0.27 mm，配對面與每齒區改用一致三角分割後，各齒位均能就座。齒面側 Ø5.6 mm 局部孔讓位，主孔最小仍 Ø5.4 mm，避免五條破邊。前兩次整合失敗與表面量測日誌保留於 `tmp/electrode-closure-*`、`tmp/electrode-seated-integrated-*.log`。
- focused 真機 26022 exit 0，日誌 `tmp/electrode-seated-integrated-third.log`；既有齒位／移動／夾具／止擋檢查保留。領域收隙先紅後綠，五個 joints tests 通過。
- V01.0R.01R 完整 CI 77945 exit 0，日誌 `tmp/lab-station-electrode-seated/ci-seated.log`。所有 hard gates green；未就座負對照與保存檔重讀也通過。

- 01S 5S：沿用四個既有模組，主生成器 364 行、checker 357 行、clamp 277 行；沒有新模組或公開介面。舊模型與失敗日誌保留，未驗的肩部试作移出來源；R34 追溯實際包絡與共同前伸，四張視圖已檢視。完整 CI 18874 exit 0，整機仍未具製造／載荷資格。

- 01T 5S：沿用既有模組，生成器 375 行、checker 376 行、arm 368 行，皆低於 380 行警戒；後續擴充需先分離職責，若新增模組仍先查 GitHub。working／extended／clamp-detail 已檢視，`platform-comparison.json` 獨立讀取新舊檔證實 50→40 mm；R35 與網格清理教訓已回寫。無新增五金或製造資格。
