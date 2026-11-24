# 雙探頭量測工作站外殼

**Status:** ACTIVE

導航：[目標](#goal) · [規格](#specification) · [驗收](#acceptance-checks) · [現行接手](#hand-off) · [執行收據](#durable-native-execution-contract) · [歷史驗證](../archive/2026-10-27-lab-station-handoff-history.md)

## Goal

以 Blender MCP 專案設計動態氣泡表面張力計與 pH／溫度計共用的可列印外殼。

## Specification

工程設計輸入依[整機設計基準DB v0.1](../verification/lab-station/18-system-design-basis.md)對回本節VOC及[C01–C13](../verification/lab-station/14-current-delivery-contract.md)；未知不得由歷史佔位默認填值。

- 探頭實物類型、原廠參考與待量資料依[外購件基準](../verification/lab-station/16-probe-hardware-basis.md)；2026-11-21補明DS18B20是不鏽鋼封裝，DST暫用玻璃滴管。r8工程候選已改短金屬頭／柔線，實物尺寸仍待量。
- 使用者確定：拓竹 P2S；250 mL 燒杯或廣口瓶；三探頭共用一杯；約 20 cm 可調伸距。
- 共用桌面底座、LCD 可調與折平、兩組分節旋鈕鎖定臂；一組毛細管，一組 E201-C 與防水 DS18B20。
- 毛細管與 pH／溫度兩頭各自獨立活動、可鎖定；前後伸縮與上下升降可分別調整，探頭角度另行手調。
- 沿用原零件演進：上臂也採兩臂結構並可獨立上下抬升，上下臂交界為四點梯形板，分別連接兩支上臂與兩支下臂；不能換成新的單自由度機構來通過測試。
- 八支連桿須為完全相同、可互換的列印件。主上臂兩端使用可換齒盤，固定側也有對齒，沿用原五金驗退齒、調角、回座及鎖緊。
- pH、溫度與 DJS-1 EC 探頭採緊湊三角配置；三個積木模組有相同公榫、母槽與按壓防脫介面，內孔依探頭不同。共用腕端快換座容納毛細管座或三探頭座，保留原調角，接頭可徒手拆裝。
- 電路空間需後開蓋，上方留通風口；開關、卡扣、鉸鍊、關節加強及可折收螢幕都屬整機操作範圍。
- 完整 STL 先交付，再整理 3MF；修正後以同一組原零件列印，不另外創造替代零件。原檔保留、另存修訂。
- 優先單次列印工作、盡量單盤，可接受立放與支撐；手臂可各自作為列印組件，但不直接預組在盒體上，也不做大量預組裝。
- 初始以 PLA、0.4 mm 噴嘴及 0.2 mm 層高設計；實際配合、支撐移除與免後加工要求須分開驗收，不能只憑排版或切片成功宣稱達成。
- 幫浦、微壓感測器、pH 前端、供電板未定案；不得把佔位模型當真實安裝尺寸。
- 第一階段交付尺寸化配置模型與外殼試配 STL；關節鎖定、探頭夾持、LCD 固定與走線需後續工程驗證。

## Acceptance checks

- 官方觸控 LCD 圖為 127.70 × 87.45 mm 玻璃，與頁面摘要尺寸分開。
- 兩節臂解析長度、可達性與每件 P2S 包絡由單元測試守衛。
- Blender 真模型、獨立 STL mm 尺寸與水密檢查；實際畫面檢視。
- 使用者確認列印後可拆除支撐與 brim；不可鑽孔、研磨或修整配合面。孔、插銷、齒面、卡扣與螺母口袋須按列印公差直接裝配、活動及鎖定；支撐安排與移除不得迫使修面，實體配合仍須量化驗證。
- 干涉判定需區分表面交叉、邊界接觸與實體內含；離線內含沿用共用CGAL分類器，先驗證封閉／自交與轉換保真，不用單方向射線奇偶判斷替代獨立資格。齒槽關節須覆蓋退齒、旋轉與重新就座的完整操作。
- 機構、干涉與列印操作驗收必須綁定共用服務目前選定的交付模型與零件身份；研究生成器或歷史模型通過，不得移用為目前交付件的資格。
- 完整制造交付前：安裝孔、螺絲工具空間、探頭玻璃軟夾、防滑鎖定、連續姿態風險、抗傾倒與實體試片。
- Human acceptance is required before moving this file to `archive/`.
- 驗收依目前共用模型的原零件逐項進行，配對呈現受測操作及同姿態出圖。歷史研究夾具、其他產品回歸和管路數值試算各自通過，不解除本機構要求。感測器電路與電測適用性由使用者另行處理，機構驗證聚焦外殼、接頭空間、實際操作與列印裝配。

## EC78 r4 操作與列印

從 [r4 交付目錄](../../models/lab-station-ec78-r4/) 開啟 [Blender 原生檔](../../models/lab-station-ec78-r4/EC78-r4-整機與雙腕操作-候選.blend)。在 Blender 時間軸輸入起始格，再播放到結束格。下表以 r4 保存的 60° 螢幕姿態為準。

| 操作 | 起始格 | 結束格 |
|---|---:|---:|
| 雙臂依序離杯 | 1 | 1345 |
| 毛細管腕端調角 | 1347 | 1959 |
| 三探頭腕端調角 | 1962 | 2386 |
| 移杯與復位 | 2389 | 3949 |
| 毛細管等高伸縮 | 3962 | 5134 |
| 三探頭等高伸縮 | 5147 | 6931 |
| 毛細管等伸距升降 | 6944 | 7660 |
| 三探頭等伸距升降 | 7673 | 8341 |

兩頭先離杯再調腕。兩段腕端調角各含退齒、正負 15°、回座及復位。可比對毛細管 [−15°](../../models/lab-station-ec78-r4/EC78-r4-毛細管-15度回座-四線.png)／[+15°](../../models/lab-station-ec78-r4/EC78-r4-毛細管+15度回座-四線.png) 與三探頭 [−15°](../../models/lab-station-ec78-r4/EC78-r4-三探頭-15度回座-四線.png)／[+15°](../../models/lab-station-ec78-r4/EC78-r4-三探頭+15度回座-四線.png) 的同影格圖。兩臂各四支連桿引用同一個網格 `V89_LINK150_shared`，列印同一款連桿八件。

可匯入 [78 件 STL](../../models/lab-station-ec78-r4/STL-78件/) 或在 Bambu Studio 開啟 [隨版 P2S 單盤 3MF](../../models/lab-station-ec78-r4/EC78-r4-P2S-PLA-78件-單盤.3mf)。列印設定與拆支撐範圍見 [r4 交付說明](../../models/lab-station-ec78-r4/README.md) 及上方驗收條件。若要從服務重切目前選定的交付件，使用 [共用 ModelSpec 入口](../../models/lab-station/README.md)。

## Source Boolean contract (2026-10-27)

- LCD 鉸鍊耳片須在每個正式布林步驟後保持封閉、零退化／薄片與零非相鄰自交；不能靠末端合點掩蓋同孔重切的缺陷。
- 沿用 `serrated_joint_verify_real` 的逐步觀測及獨立 CGAL；新增實際後殼輸入與雙側鉸鍊耳片案例，原相切 bore 反例保留。沿用既有生成、三角化、二進位讀取與驗證模組，無新模組／依賴；保存的 v80 模型、STL、3MF 不改。
- 除來源階段外，實際列印原點／毫米匯出的二進位 STL 必須獨立讀回並通過拓樸與 CGAL；只允許完全相同座標去重，不得合併鄰近頂點或修補後再驗。
- 配對接觸齒面共用週期三角分割規劃；修訂前須辨識完整雙環、唯一角點及一致方向，修訂後所有原頂點／非接觸面保留。以實際匯出幾何做就座前行程、不同對角線與過行程控制；此規劃不等於螺紋／保持力驗收。
- 保留鉸鍊軸心、孔徑及齒面位置；共用孔在耳片及齒盤合併後一次貫穿。需重驗螢幕活動／齒面與全核心 CI，不以來源階段通過冒稱整機資格。

## Hand-off

### Verified facts

- 2026-11-24 共用ModelWorkflowService新增RegisteredModelRecipe明示綁定：每配方validator／candidate／必驗清冊及contract_version，保留bearing-cup/v1舊資料。獨立程式審查曾重現重啟後換適配器未擋的P1，已加版本收據並以同版／換版、移除／改項、影像／審查拒絕驗證；26項聚焦測試。這不是實際治具生成能力，來源契約與原生適配器仍需接續。

- 通訊紀錄AgQ#1／AgA#1：使用者確認執行設備為(@M4) Mac mini M4（UPIA／MHH主機），已補主機名對應並重跑context成功；此紀錄不成為建模或服務選版的條件。

- 2026-11-23 裸件預埋治具設計輸入見[反力面／避空與MCP契約](../verification/lab-station/25-insert-fixture-basis.md)：三面432/432材料見證，卡匣燕尾高出反力面5.6mm，已拒絕直接平托板。正式MCP未註冊配方拒絕收據保留；沒有治具原生生成或新模型資格，r12仍為最新產品候選。

- DST最新工具／工法候選r12：[整件稽核與後續](../verification/lab-station/24-dst-end-audit.md)，入口 `tmp/EC78-r12-dst-fastener-access/README.md`，SHA `182c6ae56e138b410f689bc94e1d776fc18995f49e50a180368060c780a17165`。完整整機找到r11c兩內側工具碰HMI／下臂，實改兩夾緊點為外側+Y、卡匣背面埋母、夾蓋頭座加2mm；兩M3x20及一M3x25，三名目咬合3.7／外端餘量2mm。194產品與25工具原生讀回，188原角色local表面及8共母件保留。雙LLM共用32張初圖及補件，獨立核完EC線漏分類與20原面配對，有限通過單件及第1格冷工具名目靜態；三整機熱裝都失敗，只支持裸件先預埋幾何工法，實物治具／溫控／熱安全、強度／夾力、動作及首次GUI仍待驗，不稱整端／Lane A。單runtime原r7工作scene不變，未動作／切片；正式仍r4。

- 2026-11-22 共用建模路徑已接正式MCP七工具及同一AppRuntime的REST服務。非EC78 608數位尺寸杯座由查證→基準→單件雙LLM→靜態雙LLM推進到static_reviewed；公開缺資料／錯來源／未觀察／漏項／偽獨立／跳級均拒絕。原Blender工作scene/window/frame/view保持相同，未跑動作或切片。實物資格及首次GUI開檔試用pending；[規格、量測、答卷及重跑](../verification/model-workflow-pilot/results.md)，不改EC78 ModelSpec及其未決事項。

- 正式交付來源由 [ModelSpec](../../models/lab-station/model-spec.json) 選定，操作與列印方式見[本檔操作索引](#ec78-r4-操作與列印)。
- HMI 與 USB 工程候選的具名產物、切片與正反例集中在主專案 `tmp/EC78-維修姿態行程-6CDcEn99/README.md`。同源量測與重跑方式見[工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)。
- V01.0X.013 將來源檢查接到 [EC78 出圖入口](../../scripts/ec78_review_render.py)。以工程原件確認 r2 混入正式 r4、r4 第 2497 格誤用於第 2025 格連桿圖、625／542 mm 同名 PNG 互換皆在寫檔前被拒。乾淨 checkout 的回歸使用正式 r4 原生檔與 r2／USB 測試替身，重跑指令見[工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)。工程 README 的圖稿來源註記保留在主專案本機。

- V01.0X.014 的正式交付驗證要求出圖入口與服務解析到同一原生路徑及指紋，再查動作、STL 和切片收據。唯讀實查 REST／MCP、本機出圖解析及開啟的 Blender 均對應正式 r4。開發與候選升格規則見 [AGENTS.md](../../AGENTS.md)。

- V01.0X.016 的第一份連桿候選以獨立母件檔重載幾何，四個毛細管實例共用新網格。獨立重開的父階、12 個姿態及四線讀回一致；r2 建檔及錯父控制器重開均拒絕。

- V01.0X.017 的候選與正式 r4 在第 1–8341 格的 16,681 個整／半格樣本逐一比對，四支連桿的世界矩陣和四線控制點全數相符。漏掉第 1.5 格的反例被拒。收據為候選目錄內的 `timeline-compare.json`。

- V01.0X.018 的雙臂候選八支連桿共用一份母網格。獨立重開和 16,681 個整／半格樣本的雙臂矩陣、四線讀回一致。拆成兩份網格、錯接另一臂控制器、鏡射母件均被拒。候選及收據在 `tmp/EC78-雙臂連桿-alklvgc9/`，原入口加 `--both-arms` 可重跑。

- V01.0X.019 的整機候選加入四片鍵合齒盤，共用第二份母網格。12 個具名角色與四線的 16,681 個樣本一致，另核對退齒及回座等 24 筆關節相對矩陣。錯接另一臂、對調肩肘父逆矩陣及繞錯軸均拒絕。候選與收據在 `tmp/EC78-齒盤拆建-2we4alc8/`，用 `--both-arms --with-keyed-disks` 重跑。

- V01.0X.01A 的候選重開匯出 12 件 STL，與正式原生檔的同匯出流程逐位元一致。連桿重匯檔對正式 STL 的直接座標比較仍拒絕，工程包沿用已核對的 78 件正式 STL 和單盤原位元。盤面 78 件位置完全相符，歷史 v80 盤被具名清單拒絕。重跑入口為 [workstation_component_export.py](../../scripts/verify/workstation_component_export.py)，收據在 `tmp/EC78-齒盤拆建-2we4alc8/export-qualification-v3/`。

- V01.0X.01B 的具名候選通過隔離 Blender 取杯與正式 MCP 新切片。Run `460ce4c36f574d77a4e02a8085c70e73` 匯入並檢查 78 件、零失敗，P2S 單盤的 78 個盤面表面差異為零，REST／MCP 下載逐位元一致。正式選版仍為 r4。候選、規格及收據在 `tmp/EC78-齒盤拆建-2we4alc8/candidate-qualification/`。

- V01.0X.01C 核對其餘十組原生家族，合併七組分開存放的等價網格，三組原有共用關係保留。九組對應 19 份正式 STL，螺絲包絡只作原生參考。獨立重開 33 角色與四線，16,681 個樣本一致；拆散母件、改網格屬性及錯接襯套約束均拒絕。具名候選另通過取杯及公開 MCP 重切，Run `57e3b0027cbf412496849cf9862c9c2a` 的 78 個盤位差異為零，REST／MCP 一致。檔案及操作索引在 `tmp/EC78-重複件-ntjBzC/README.md`。

- V01.0X.01D 增加腕端動作覆蓋檢查，從正式固定座與卡匣獨立列舉全部網格後代。初跑找出三個漏列的毛細管參考網格，補驗後 55 個角色及四線在 16,681 個樣本一致；正式腕端階層的 23 個網格角色全部覆蓋。只從收據拿掉 DST、保持候選檔案相同的反例被拒絕。工程 README 集中提供 DST 與三探頭母件、回接候選、逐件 STL 和覆蓋證據。重跑入口見[工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)。

- V01.0X.01E 將 DST 和三探頭母件擷取、獨立附加讀回移入 Git 追蹤入口。9／11 個角色的網格及父階一致；以三探頭母件冒充 DST 被拒。整機回接仍使用工程腳本。重跑見[工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)。

- V01.0X.01F 增加腕端回接與全行程比較入口。基底候選及腕端母件均核對收據指紋，替換後保留原物件和動畫。將三探頭母件換入 DST 時，驗證在另存前拒絕。重跑見[工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)。

- V01.0X.01G 修正連桿與齒盤母件回載時的重複材質引用，獨立重開檢查所有拆建角色的網格狀態。

- 腕端已由獨立固定座與卡匣母件在空白 Blender 場景重組四種配對。正式 r4 的四種就座組合皆無卡匣及受檢子件與固定座的實體交集。未按壓卡扣仍有抽出止擋。可操作場景及介面量測在 `tmp/EC78-腕端重組-sCLpVu/README.md`。

- 電路盒板材候選已從正式 r4 擷取底盤與上框，另建 3 mm 側板、L 角材及固定件。後蓋 0–90° 對新增件取樣與側板／穿壁接頭直進量規通過。候選、裁板孔位及量測界線見 `tmp/EC78-板材箱體-hAaf2x/README.md`。

- 板材箱體已裝入正式 r4 副本。右側上緣與角材新增 EC 線束缺口，六個代表姿態及後蓋掃掠取樣通過。內側穿壁螺帽以薄壁套筒量規驗證旋轉與退開。整機拆裝場景及新版裁板表見 `tmp/EC78-箱體整機-NiWZOt/README.md`。

- 後蓋維修候選加入薄壁套筒、延長桿、棘輪和手指量規。10° 短擺、工具進出與左側板拆出取樣通過。四支角材各為連通網格，前固定耳加對稱肋，上框內原柱與鉸鏈分件固定仍待處理。檔案及裁板表在 `tmp/EC78-後蓋維修-hWiJY5/README.md`。

- 上框分離網格整理為左右前柱、後固定耳柱與四個後鉸鏈座，採 M3 軸向固定。後蓋掃掠、10° 棘輪與左板路徑重新取樣。整機候選和支撐孔位見 `tmp/EC78-支撐模組-Cp7faz/README.md`。
- 三面角件整機候選改用八個共用網格，保留後蓋定位件。逐件檢查 M3 工具進退、緊固件退出、角件拆出及逆序回座，並重開驗證後蓋、10° 棘輪與左板。右板拆除為起始條件。檔案、孔位及取樣範圍見 `tmp/EC78-三面角件-GhLsX9/README.md`。

- 2026-11-19 的腕件單件候選 r2 補實上方 A 開口及 C 孔外緣 B 缺角。A／B 標記點材料沿局部 X 為 8 mm，C 孔外圈半徑暫設 10.2 mm，C／D 名目孔徑 5.40 mm、孔距 32.00 mm 保留。候選經現有 Blender runtime 另存、重讀及正反／俯／斜視與中央薄片取證；工作場景、視角、影格與原物件狀態一致。重讀網格 910 頂點／1,824 面通過 CGAL 與五截面檢查，首份零面積面候選反例仍被拒絕。第二上下文 LLM 共用原圖與重讀網格，獨立判定兩處局部修復通過。檔案、暫定尺寸、前後圖、收據與完整複核見 `tmp/EC78-level1-wrist/README.md`。本結論限兩處修復，腕件其他功能輪廓及配對另驗。

### Open failures

共用MCP的非EC78試點仍缺首次GUI開檔／無作者指引試用；目前禁止切工作場景，故此項未執行且不能升成完整Lane A。數位單件與靜態雙LLM通過不解除實物、動作或製造門檻。

實印、直接裝配、保持力與載重仍缺實體證據。試片與最近的 P2S 探索結果見[任務索引](00_INDEX.md#接手)。整機拆建候選的網格、裝配、整／半格全行程及新切片已有數位證據，實體接口和載重仍待驗。

### Next step

先完成治具來源artifact／SHA／角色／基準的typed契約及解析窄port，再實作並註冊insert-support-nest原生適配器。接共用NativeRunner、單runtime保存重讀與共用取證，補錯來源／錯角色／缺前置及實際同版雙LLM；不能以已完成的配方註冊軟體替身當成原生治具已生成。W1實物／材料等未知仍依原責任表收斂。

### r5靜態配對歷史收據

以下為歷史候選，不是目前接續選版；目前版本與下一步依任務索引及本節上方交接。

上輪整件重建r3及兩階段複核的第1級證據保留於 `tmp/EC78-wrist-whole-rebuild/README.md`。本輪依第2／3級把r3與原銷、M5五金和快換固定座實際靜態配對，原對向座與腕件齒面同向、旋鈕離座，對向座／螺帽對r3有約123.646／19.254mm³穿透。最初靜態試案r4再因局部承靠環懸空2.53549mm及圓形銷頭對原六角沉孔的局部承靠退回，原檔及答卷保留。

交付 `tmp/EC78-wrist-static-fit/EC78-r4-wrist-static-pair-r5.blend`，SHA256 `2befc44683818bb431f9f00cbcf543684be1d3d82f23d31b9baf9f1b555053c3`。此r5為候選迭代號，正式ModelSpec仍為EC78 r4。第三軸座沿X移近主板8mm，頸端名目偏置9.1降至1.1mm、名目頸寬15.6增至24.8mm；保留軸座自身深度、4.2mm螺帽腔及3.4mm名目座底。整個快換頭用同一proper剛體變換安裝；對向齒面與腕件共用24齒週期三角分割，中心補承靠環，旋鈕增加一體承靠頸。另在兩個連桿銷端填平無用沉孔；原銷、卡扣及M5五金形狀保留。修改的五件先以保存精度查完整性再驗配對。

保存檔三圈1152齒面取樣相貼，M5螺帽包絡全厚坐底、末端約露0.7mm，旋鈕兩承靠端約0.002mm讓位，兩銷端名目游隙約0.402mm。21件全部210對無新增穿透；三組原探頭／襯套名目交集明列未資格。獨立LLM先實看50張原圖，再自寫射線用不同半徑與相位抽查，重算5改件CGAL／單實體、210配對及錯齒、錯六角、錯銷軸反例，判具名腕部第1–3級數位靜態幾何通過。全部圖、原生讀回、反例、指紋和獨立原答／終答見 `tmp/EC78-wrist-static-fit/README.md`。

本輪沿用唯一Blender runtime，隔離資料取證；每次回呼原物件狀態、視窗場景、影格與視角比較相同。交付有核心靜態配對和完整卡匣／連桿背景兩場景，均第1格，0動畫Action、0外部庫；未改使用者工作檔或正式來源。規則新增功能承靠環與完整壓緊路徑判讀，不能以外包絡或零穿透替代。

### 整機靜態回裝續驗（2026-11-20）

回到任務規格後發現：r5填平兩支連桿端部沉孔，違反八支同母件可互換；整個快換頭翻轉又會改變原探頭工作方向。上述局部配對證據保留，但不把r5當整機可接續候選。第一個保留翻頭的整機試案r6也已退回；未評估世界矩陣造成的錯取景另封存，不用作通過證據。

接續候選 `tmp/EC78-wrist-static-machine/EC78-r4-static-machine-wrist-r7.blend`，SHA256 `2462e792c124301950f5f0a233afc82c7debfea3ae21582a32a1f2e3ef370732`。以實際工作檔第1格評估快照作背景，不開新Blender、不切工作場景。八支連桿恢復原母網格，C銷頭加寬直徑13mm／厚3mm；腕件以一體上橋跨過原對向座，接到前側齒盤，保留原卡匣、探頭方向和位置及線端。M5螺栓／旋鈕反向配對，螺帽從外側入座；不增加鬆散墊件。175個未改背景表面世界誤差上限0.000055mm，全部8支連桿data相同。

保存後獨立重讀181網格與全部世界矩陣；四改塑膠件CGAL／單實體、3圈1152點24齒、C/D四組功能承靠環、M5螺帽坐底和端露0.700mm已有實測。41對候選AABB篩選後精確實體檢查無新增穿透；其中曲線的17對需補查，僅在診斷副本合併12位小數重複點後封閉，無補面/加點，交集均0。原探頭／襯套三組名目交集仍未資格。錯齒、錯六角、錯銷軸及r5連桿互換均有真實反例。規格、原圖、局部隔離與0.4mm剖面、各次狀態還原收據見 `tmp/EC78-wrist-static-machine/README.md`。

獨立LLM先收整機與局部18原圖，再看23張裸件／剖面，主動要求橋根與旋鈕新月形開口補證；補圖已同runtime完成，共用同批證據進第二階段。獨立終答`stage2.md`實看補圖並重算後，解除橋根連通與旋鈕新月形暗口疑點，判本輪改件第1格限定數位靜態通過。原卡扣薄唇自身材料／保持力及三組探頭／襯套交集未取得資格，未納入通過。91原圖已逐張核對指紋；不得用此局部靜態結果替代全機材料與功能驗收。接續維持第1格靜態範圍，不進入動作或切片；實物牙長／預緊、材料／承載、原卡扣薄唇與襯套、實際杯位仍待驗。正式ModelSpec仍EC78 r4。

### 三探頭原件與外購件基準續驗（2026-11-21）

實際工作視窗已是r7整機、第1格、單視窗。8件裸件48圖、5組總成30圖及6剖面共84原圖取自同SHA快照；181來源網格／矩陣核對後取證，原工作狀態hash77d25ffb…cf922前後相同。獨立LLM先交整件答卷，再讀數值並自行重建8單體、對接口共剖。新審查檔 `tmp/EC78-probe-clamp-static-review/EC78-r7-三探頭固定鏈-審查.blend` SHA256 `960db44908864bae506f6d300cd781d033ad7f0d5c5d1c9369c49cdbb0ea3a75` 保留181原件、8連桿共母件，4場景只加配色／剖面，不是r8結構修正版。

確認固定鏈是卡匣→EC主軌→EC副軌/T主軌→T副軌/pH主軌，三對最近名目間隙約0.221534／0.230001／0.230018mm。T到card5.625mm不能判浮空；EC原空環除了傾斜探頭環，還承接實際副軌，下段也有體積連通，不能稱僅上細片連接。保錯接口的EC原型已退回隔離，未保存新結構或改工作檔。主軌中段指定根厚0.81mm、副軌1.34mm與上端0.15mm殘唇須分清；彈性頸1.17×1.76mm、card腹板兩端、socket薄唇及軟材壓配仍未資格。8件封閉單體不是整件設計通過。

使用者本輪補明實際種類；新[外購件基準](../verification/lab-station/16-probe-hardware-basis.md)連回原任務E201-C／DS18B20，避免未讀現成資料便把工程BOM問題丟給使用者。現有T名目桿Ø6×115mm；DFRobot DFR0198參考金屬頭Ø6×35mm、後接線，尚非使用者版本認定。35mm條件對照顯示維持原末端時現夾位不在金屬頭內，維持原上端又使末端上移80mm。接續先分開金屬頭／柔線、可夾段與量測端，不再沿長桿佔位宣稱真探頭配合。DST按暫用玻璃滴管分粗直／變徑／細尖段處理；EC實物尺寸只確認與pH相近。正式3MF唯一PLA配置含soft_liner名稱物件，仍缺柔材資格。全部來源、數值、前兩階段原答與失敗試案見 `tmp/EC78-probe-clamp-static-review/README.md`。下一步回到這些外購件第0級與支承規格，仍不跑動作、不切片、不升格。

### r8短溫度探頭與滴管粗段固定（2026-11-21）

實際結構候選入口 `tmp/EC78-r8-probe-rebuild/README.md`；原生檔 `EC78-r8-短溫度探頭與滴管粗段夾持.blend`，SHA256 `e2d7b9f10662fa060feb65e07ad83611053c6c810cc02addabab7cf9fa75a6a4`。由r7第1格背景改7來源角色、加11角色（含參考杯），174來源角色表面保留；192網格保存重讀。DS18採具名Ø6×35mm金屬頭／Ø4柔線參考、五孔8mm節距32mm選位導軌、分體滑套／夾蓋／軟襯及M3埋母；滴管改有空腔粗Ø6／細Ø2及錐段，粗直段完整夾持。串接介面、EC/pH、腕部及8共用連桿保留。

兩輪獨立審查分別拒絕「上下止擋困住封閉滑套」及「支臂／埋母座侵入滑孔中段」，最終移除底擋、加入根部斜肋、union後全長重切滑孔；軟襯端唇Ø6.4讓位，主筒23–33mm接觸帶不擴張。失敗檔／原答保留。最終102原圖綁同一保存檔，共用取證；既有r7工作場景／影格／視角hash前後相同，沒有新視窗、動作或切片。讀回、實際反例、全長滑孔、孔位表及獨立終答在同一入口。新件與名目位置僅數位靜態範圍；實物尺寸、軟材、夾力、埋母工具、承載、原卡扣薄唇與EC/pH襯套仍待驗。正式ModelSpec仍r4，不升格。

### r9溫度座工具與根部續驗（2026-11-22）

接續候選入口 `tmp/EC78-r9-temperature-service/README.md`，新版 `EC78-r9-溫度座螺絲工具與根部修訂.blend` SHA256 `d80bb217e3cbb17936e749e8d3368029f8ae16d644812b2a122b32b86f4bfb9d`。實際改9角色、183來源角色表面保留、192產品網格保存重讀，原三座接口差異在0.001mm³內、八連桿共母件。夾蓋M3改外側+X驅動／埋母移至可拆蓋，三六角AF從實際2.252修為2.5；高度鎖銷錯開8mm到局部Z−57，導軌自由端延至−100保留最低選位全長支承；座台9.6、埋母齊平、根部R3內凹補料。孔位、三螺絲4.7/4.7/4.8mm名目軸向重疊、1/1/.9mm端餘量及反例均在同入口。

完整杯在位三直軸工具均碰壁，沒有放行此狀態；移杯服務、裸件預埋是明列操作前提，原生05–07保留整機／探頭／線但移杯，08–10只有裸件熱裝。56張首批同源圖供獨立上下文先交卷，再讀量測；正軸無影圖掩蓋六角輪廓，獨立要求的6張頭側補圖已同runtime追加，原圖與原答保留。獨立抽算三螺絲、肉厚、三工具／三手對全部191保留產品均無>1e-4mm³穿透，三杯在位失敗亦重現；未定位本輪新根部／耳根必修幾何缺陷。完整T座仍待功能／材料驗收，原按壓窄頸1.17×1.76mm不能單憑窄就判裂損，也不能因未改而取得保持力資格。

使用[塑膠鎖點標準](../engineering/model-rubric.md#塑膠鎖點埋母與工具)及project skill接續同類設計，原廠埋母孔深／肉厚、FDM根部過渡、工具與手參考包絡分開記錄。工作視窗仍r7第1格、1視窗，原態hash77d25ffb…cf922全程相同；沒有場景／視角切換、動作、切片或正式升格。下一步依獨立終答處理實物尺寸、材料／層向／保持力與真正工具進退；未授權前維持靜態範圍，不把本輪幾何結果稱全機合格。

### 專案層級業界方法審查（2026-11-22）

使用者指出業界參考須涵蓋專案。已建立[專案審查規則](../engineering/project-review.md)、[業界適用性與查閱層級](../engineering/industry-basis.md)及[EC78／工具鏈差距快照](../verification/lab-station/17-project-engineering-audit.md)，由AGENTS／project skill／工程導航導入。覆蓋產品基準、系統／模組、材料／工法、裝配維修、組態可重建、LLM校準、MCP契約及使用驗收，附可判定條件與Lane A分母。ISO僅目錄／摘要者明標，未宣稱條款合規或認證；公開NASA／NIST／MCP與AIAG方法依其適用範圍使用。

本輪是文件及現有證據審查，沒有操作Blender、模型、工作場景、服務或切片。確認r9局部工具證據不能解除整機載荷／材料／使用維修契約；移杯與裸件預埋須回需求作差異評估。十個PA具名發現分P0／P1，W1到W5只列改善交付及驗收，沒有冒充已實作。接續先W1整機設計輸入與未知責任表，再按功能／介面及最早缺證層級推進；維持r9靜態候選、正式r4，不自動跑動作／切片。

文件DCC、architecture SSOT、ModelSpec與request_script_authority四組針對性測試共70項通過，git diff --check通過。這些結果只證所測契約，沒有驗收整機、真實公開MCP或LLM整體可靠性。此輪未新增通用模組或引擎，未變更正式ModelSpec。

### W1整機設計輸入與未知責任（2026-11-22）

[DB v0.1入口](../verification/lab-station/18-system-design-basis.md)拆成六個單題文件，15項DB對回既有C01–C13；10個I介面、7類MP材料／製程、18項U未知及13項V控制計畫交叉連結，來源帳記原文行／頁、原廠查閱及限制。保留C對照的Verified-by空缺，未把V計畫當成功收據。初始P2S／PLA／0.4／0.2、250mL／約200mm、雙臂雙桿／8互換連桿、三座／雙腕、免鑽磨等已有要求保留；資料不足的載荷／壽命／精度／材料／液體／杯及探頭實物均不填假數值。

親查DFRobot、HINOTEK、Bambu設備與PLA Basic TDS；追回10-model.md中的Waveshare ESP32-S3-Touch-LCD-5原官方來源與尺寸圖。實際SKU／PCB版本仍未確認，原圖本輪web無可讀文字／下載403，沒有以網頁摘要的另一組尺寸覆寫玻璃／孔位；不得再以「未知品牌」要求使用者重報。歷史V3 OD70/ID66、直上100及長桿／研究線長明列不承接至目前交付。材料TDS試片條件不轉成機件許用值。

工程代理承擔U閉環及測試規劃；實際量測／物理測試資源未指派的限制列U18，不假裝已有設備或派給使用者。接續先查實物身份／基準／質量與材料，再收斂載荷與接口門檻；候選移杯服務需U09需求差異評估。這輪沒有改模型、連Blender、跑動作或切片。原生r9 SHA及正式ModelSpec未變；來源／文件檢查收據在 `tmp/ec78-design-basis-2026-11-22/`，僅證文件身份與參照，非工程放行。

### 共用建模路徑（2026-11-22）

使用者釐清專案目標是未來所有模型均有正確建立路徑。新增[共用流程](../engineering/model-building-workflow.md)及[可填任務包](../verification/model-template/README.md)，接AGENTS、project skill與DCC導航。共用P0–P8包含用途／交付層級、技能／工具盤點、repo／原廠／業界／GitHub查證、需求與未知、方案／介面／材料、驗證先行、受控候選、LLM整件與反證、獨立共證及可用交付。功能機構、視覺資產、掃描重建分支各有判準及不適用理由，EC78只作個案，不沿用其尺寸或材料。

範本分basis／interfaces／materials／verification／evidence／delivery，沒有預填工程數值或完成狀態；小任務可沿用既有段落，不複製空文件。四個路徑反例明示未知／用途差異／資料重建／禁止動作的處理；這是程序設計，不宣稱新模型類型已實跑或MCP通用階段守衛已完成。本輪未改模型、連Blender、跑動作或切片。EC78原W1／r9證據保留其界線。

## Screen clamp control contract (2026-10-27)

- Shared immutable clamp values own pitch, axial seating, target tooth angle and passive-pin float. Reuse the existing five-phase motion; do not duplicate its ramps in Blender bindings.
- Existing fold behavior defaults to a zero-degree target. An explicit target is finite and within the starting angle; physical clamp endpoints must lie on the joint's indexed tooth angles.
- Active screw follows body rotation and subtracts screw lead; passive pin and retainer follow body rotation and the same axial float. Preserve all five original rigid identities and mesh data.
- Baked hardware coordinates may have an off-axis object origin. Keep the actual shaft coaxial through screw rotation by compensating Y/Z around the existing hinge; factor the hinge offset into polar radius/phase so each output uses one trig call and reads raw progress directly. Do not chain a driven custom property into other drivers: appended controls must update without a one-sample lag. Every indexed target must be bound to the real original roles and survive full-file save/reopen, with raw local surfaces and rigid identities preserved.
- BDD: given each indexed target from 0 through 60 degrees, forward/reverse numerical and evaluated-driver poses agree, including after save/reload; removing rotation-follow or retainer-float must fail. Invalid geometry roles or binding state are rejected before mutation.
- This contract is a dependency of the shared native-revision service. Control fixtures do not qualify full model collisions, complete hardware tolerances, printing or holding force; no public revision capability is claimed before its adapter and delivery paths are integrated.

## Native revision service contract

- Input is a registered recipe identifier and validated mechanical parameters. No caller-supplied Python, native path, output path or client-specific version selector. The shared application catalog resolves the current selection; a narrow artifact port resolves its unique native file from the verified checksum manifest and returns typed provenance.
- One injected application service orchestrates the existing Blender lease and socket adapter for every client. An isolated factory process used for research is not a second public runtime or acceptance path.
- Source hash mismatch, unknown recipe, ambiguous native source or invalid parameters fail before Blender mutation. No fallback to an older directory. Revisions use exclusive new output directories; source files and the selected delivery are not overwritten or promoted automatically.
- Any required input triangulation or coordinate rebase is an explicit registered preparation step with named owners and preservation evidence. Invalid source surfaces cannot be silently repaired or relabelled as validated geometry.
- After each source operation, validate the affected surface independently. Save/reopen checks include original object identities, descendants, all rigid controls, external-library absence and unchanged unrelated surfaces. Actual binary STL bytes must pass topology and strict geometry checks.
- Capture the selected spec, print target, request and complete source receipt before queueing; preparation and execution consume that captured context without selecting again.
- Complete the same-identity STL set before deriving a new 3MF. Unchanged parts retain source bytes; changed parts carry source/native/export provenance. Reuse the existing slicing and packaging services for single-plate qualification; a successful imported-v80 run does not qualify a revised candidate.
- REST and MCP submit optional closed revision intent to the same DesignPipeline and existing JobStore. Invalid or conflicting spec/revision inputs create no job; the native import stage consumes the captured context and the same-product port, then shares geometry, mechanism applicability, slicing and packaging stages. Unknown remote completion remains RUNNING and quarantined; verified late receipts may resolve isolation but cannot retroactively qualify skipped stages or replay the command.
- Native job downloads and packaging share one closed public-file policy; source snapshots, programs and execution receipts remain private, including aliases and future unknown directories.
- NativeProductPort returns one job-relative product receipt. Its filesystem adapter reuses the complete STL writer before revising the captured plate template; no second geometry or plate rewriting implementation lives in verification. An invalid plate retains completed STL evidence but cannot publish a successful product receipt; existing destinations remain untouched.
- BDD rejection cases: missing/malformed selection; stale source hash; multiple native candidates; unknown recipe; pre-existing destination; failed intermediate geometry; missing/extra/replaced part identity; unsaved driver mismatch; failed source restoration. Each failure retains diagnostic evidence and cannot publish a successful result or update the current selection.

### Verified native source boundary

- The current catalog supplies a parsed ModelSpec once. A narrow async source port resolves the single `.blend` explicitly listed by that selected root's SHA256.json; unlisted historical native files never become fallback candidates.
- Every manifest entry has a canonical relative path and a valid SHA256. All listed files are checked; the selected STL glob must have a nonempty, capped set of files with manifest entries. Symlinked entries, escapes, duplicate keys, stale/missing files, ambiguous listed natives and incomplete part provenance fail before any Blender call.
- The result is immutable typed provenance with root-relative paths, native and selected-part fingerprints, manifest fingerprint, verified-file count and aggregate byte budget. It certifies identity at read time, not native format, geometry or printability. The execution adapter must stage and recheck these fingerprints before editing.
- BDD positives include nested/Unicode parts, an unlisted historical native, and a changed current selection. Rejections include invalid manifest paths/digests/types, missing/stale assets, duplicate listed natives, missing/extra STL identities, empty selection and import caps. No error exposes host paths or silently selects an archive.

- Existing list_artifacts adds optional default_native from that exact validated discovery snapshot. An identity error is explicit native unavailability; it does not change selected input artifacts or imply imported-STL failure. Source lookup must not re-query the mutable selection provider during one discovery response.
- The production composition root injects the filesystem source port into the same ArtifactCatalog used by DesignPipeline. Both REST and MCP serialize its common result; no native operation or readiness claim is added by discovery.

### Source snapshot contract

- Before any native modification, resolve the captured ModelSpec again through the same source port and require the complete immutable receipt to match. Never re-query the selection provider during preparation.
- Stage all manifest-declared assets and the exact manifest bytes under an exclusive job-relative directory. File bytes are bounded by the verified aggregate size and each staged digest must match; reject pre-existing destinations, symlinks, invalid job identifiers, source changes during copying and incomplete copies.
- Return a typed job-relative snapshot receipt only after the copied set and original source recheck pass. Retain failed diagnostics without a successful receipt; never overwrite the source, current selection or another job. Cancellation must drain any started file worker before returning, including repeated cancellation.
- BDD: a successful snapshot is independent of later original-file edits. Rejection controls cover stale receipts, tampering during copy, source-manifest changes, existing outputs, missing/extra files and cancellation while the worker is live. Snapshot identity alone is not native geometry or print qualification.

### Native scene lifetime contract

- Within the existing serialized Blender request, isolate original local IDs by temporary names, append the verified source's single scene and all declared object identities, and run operations under an explicit temporary scene/view-layer context. The user window's scene and original file path must remain unchanged.
- The executor operates on staged handles only. Reject linked original data, non-object modes, unexpected source identity, multiple input scenes, cross-boundary dependencies, pre-existing outputs and source overwrite. No public arbitrary script or path input is introduced.
- The subset writer must include all staged objects, preserve their names and dependencies, and fail before writing if a staged object references an original ID. A separately reopened output must contain the complete active scene, correct parent/driver relations and no external library references.
- Cleanup always exits the override, removes newly created IDs and restores original names. Before/after snapshots verify original ID identities, object transforms, raw mesh topology/coordinates, parenting, custom properties and their editable UI metadata, driver definitions, selection, visibility and active context. Any failed cleanup or original-state mismatch is a restoration error, never successful qualification. Desktop UI layout is outside this snapshot contract and must not be claimed preserved.
- Pending native output is published exclusively only after cleanup and the original-state check pass. A late output collision preserves that existing file; an exception after writing pending bytes removes only the owned temporary file. A malformed native with a correct fingerprint still fails as a typed native-scene error after restoring original state.
- BDD controls cover success, raised operation failure, source mismatch, multi-scene source, original-name collision, planted original-mesh reference, new-ID cleanup and existing-output refusal. A factory fixture is isolated evidence only; the production shared-runtime gate is still required before public delivery.

### Internal execution authorization contract

- Only the internally derived complete program may receive a temporary sandbox exemption and its finite positive deadline. The same callback supplies both decisions; static registered generator/verification exemptions remain unchanged. Neither code, paths nor grant issuers are exposed as request parameters.
- A grant belongs to the issuing asyncio task and lexical scope. Concurrent requests, inherited child tasks and copied thread contexts cannot borrow it. Exiting the scope revokes all copied contexts, including a copy later re-entered by the original task. Nested scopes restore the outer grant; errors and cancellation revoke the completed scope.
- The production native runner must create the grant inside the actual worker held by the existing Blender lease; creating it in a parent before spawning that worker is invalid. Repeated cancellation must drain that worker before releasing the lease. A socket observation timeout does not prove the Blender callback completed or that original state was restored.
- BDD controls independently exercise cross-task replay, copied-context resurrection, exact-code mismatch, nested failure, cancellation, invalid deadlines and a real loopback socket with a shorter default timeout. An unsupported transport must reject an explicitly requested scoped policy rather than silently discard it. These adapter contracts do not establish public native revision or manufacturing qualification.

### Closed screen geometry and STL contract

- The registered screen-clamp request accepts only its recipe identifier and a valid indexed target. Geometry planning lives in `screen_revision_plan`; no source path, output path, code or arbitrary Boolean operation is a request field. Binding the validated target to a complete native job remains part of executor integration.
- Source preparation names every owner: three existing fastener meshes use vertex-preserving CDT; the two screen print owners and the pH wrist bind to their current, receipt-verified canonical STLs. Explicit fixed-axis registration must satisfy bidirectional point discrepancy and physical handedness before rebasing; it is not proof of bijective topology equivalence. Unrelated rigid frames remain within the declared numerical registration band.
- Geometry changes only the original back shell and lid. Every source step uses the existing independent closedness／self-intersection checker; material witnesses additionally prove the bore removed material and the integrated stop added it while adjacent controls retain material. Missing or ambiguous canonical identities and changed canonical bytes fail before mutation. Skipping either Boolean must fail specifically for missing material change.
- Temporary-scene operations use explicit collection／depsgraph data APIs; a scene/view-layer override does not authorize window-dependent operators. The original window remains on its original scene. Save/reopen compares all object identities, raw geometry, frames, parents and driver relations, with zero external libraries.
- Build the complete original-identity STL set before deriving any 3MF. Unchanged parts retain exact source bytes; changed parts use canonical print coordinates and actual binary output is independently checked. Reject extra/missing identities, stale source/native receipts, empty/incorrect geometry verdicts, existing destinations, mid-validation output tampering and extra files. Only final set/hash verification may write the output receipt and checksum manifest. Cancellation drains workers and never removes another job's receipts.


## Durable native execution contract

- NativeRunnerPort consumes one PreparedNativeRevision and returns a job-relative NativeRevisionResult; it never reselects a source or creates a second job store. NativeRevisionService and the composition root inject the existing port, lease and exact-program authority. Public execution remains a separate delivery qualification.
- Each existing job owns an exclusive native-execution directory. Pending identity, callback start, terminal and acknowledgement are bounded, immutable JSON receipts, flushed to disk and published without overwriting. Identity binds protocol, nonce, generated program SHA and source SHA. The generated program also pins its transitive Blender and host-checker source files; dependency reloads come from the existing import-closure helper.
- The closed callback reuses source preparation, Boolean/material checks, controls and NativeSceneSession. It writes its native candidate only after the original snapshot matches, then records terminal state. Restoration failure, missing or incoherent receipts, altered outputs, symlinks and mismatched acknowledgement never release quarantine. A failed operation with proven restoration may release it while preserving the private error.
- Socket success, timeout and disconnection do not replace the terminal receipt or trigger a replay. Repeated cancellation drains dispatched work; queued work cancels before reservation or dispatch. Only a matching, restored terminal with verified output fingerprints can be acknowledged and resolve that execution's quarantine.
- Startup inspects durable receipts before generic orphan-job recovery. Unresolved native run IDs remain excluded from ordinary interrupted-job failure marking; native recovery failure cannot serve scene-changing requests. A persisted pending state is uncertainty, not proof of a live callback.
- The existing native factory --all includes the actual callback program, an independent original-scene comparison, full-file reopening/control motion, complete same-part STL and same-template Bambu loader checks. This is isolated qualification, not public MCP, physical fit or load acceptance.

## Failed-restoration recovery contract

- A callback terminal with `restored=false` remains an immutable failure. It must never be rewritten, acknowledged as ordinary success, deleted, or hidden outside the job scan to unlock Blender.
- Recovery requires proof that the same callback ended. Preserve the failed live scene as a new native file and record its digest before any reset; preserve the original input and all job receipts.
- An explicit maintenance reset may load only the verified current catalog native, after an independent isolated Blender load produces the expected object identities, raw surfaces and active-scene membership. Read back the loaded shared runtime and require equality to that baseline, with no external libraries and the original source SHA unchanged.
- Record reset as reset, not restoration of the previous operator scene. A separate durable receipt must bind the failed execution identity and terminal digest, the preserved failed-scene file, selected source, independent expected baseline and observed state. Invalid or missing evidence keeps quarantine. The old job remains failed and cannot publish its pending candidate or continue slicing.
- Startup recovery must validate the separate receipt before releasing quarantine. No public arbitrary-script capability or caller-provided model path is introduced; all clients continue using the same catalog and application services. Resume a new run only after readback and recovery checks succeed.
