# 雙探頭量測工作站外殼

**Status:** ACTIVE

導航：[目標](#goal) · [規格](#specification) · [驗收](#acceptance-checks) · [現行接手](#hand-off) · [執行收據](#durable-native-execution-contract) · [歷史驗證索引](../archive/2026-10-27-lab-station-handoff-history.md)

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
- 幫浦、微壓感測器、pH 前端、供電板未確定；不得把佔位模型當真實安裝尺寸。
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

- r7 整機第 1 格已有[可搜尋的 181 個組件位置與共用幾何編號](../../models/ec78-r7-component-index/README.md)。三探頭腕件為 EC78-TRI-036。[r4／r7／r12 雙腕十個位置對照與副本](../../models/ec78-r7-component-index/cross-version/README.md)按原生幾何核對。已擴充為[全機逐件盤點與 r4 雙腕機構修訂候選](../../models/ec78-r7-component-index/cross-version/whole-review.md)，初驗為首格靜態。[15 對首格剖面與承靠修訂](../../models/ec78-r7-component-index/contact-review/README.md)已收錄 15 張可逐對開啟的原生相機圖及交付指紋，並將 DST-033 改為共用 G101；已有[雙腕單位載荷求解基準](../verification/lab-station/wrist-fea/README.md)，第 1 格由現有 Blender 重讀兩腕及後代共 41 個位置，取得[相對 C 與 M5 的力臂](../verification/lab-station/wrist-fea/load-arms.csv)。已查得三探頭腕為鏡射基底，表中 RH 欄位按實機右手定則，兩端[卡匣扭矩界線](../verification/lab-station/wrist-fea/README.md#卡匣重量對齒座的扭矩)已用整機頂點逐點核對。[齒座滑移觀測基準](../../models/ec78-r7-component-index/contact-review/stress-plan.md#齒座開始滑移的觀測基準)已用正反半齒錯相驗證。[雙腕 M5 試裝五金](../../models/ec78-r7-component-index/contact-review/README.md#雙腕試裝五金)已核對 28 mm 頭下長與 20 mm 太短的反例。[退齒控制鍵與鎖件](../../models/ec78-r7-component-index/contact-review/README.md#退齒後螺栓能否留在螺帽內)對回 2 mm 指令，28 mm 栓名目留入 2.70 mm，25 mm 栓會脫離。[腕件試驗詢問稿](../../models/ec78-r7-component-index/contact-review/lab-inquiry.md)已備妥，承接及排程待確認。[雙銷支承敏感度](../verification/lab-station/wrist-fea/README.md#銷孔支承敏感度)另核對兩銷反力與接觸假設。[四接點首次承靠](../verification/lab-station/wrist-fea/README.md#四個腕銷的首次承靠)已界定單一銷孔消隙與彈性撓度的差異。實際承載待成件重量、重心、線束拉力、支承及材料輸入。

- 正式交付由 [ModelSpec](../../models/lab-station/model-spec.json) 選版，候選由[任務索引](00_INDEX.md#接手)指引。
- 共用建模服務已有版本化配方註冊，治具設計基準見[反力面與配方契約](../verification/lab-station/25-insert-fixture-basis.md)。
- 配方 v4 的兩次公開 MCP 重跑均通過單件雙審，保存重讀後的兩組工件與治具網格與定位修正版一致，各十六視圖的解碼像素一致。當時的工具全行程待驗。[重跑與來源契約](../verification/lab-station/25-insert-fixture-basis.md#定位治具的實際驗證與重跑)
- [可重複組件拆建計畫](../superpowers/plans/2026-11-12-ec78-repeatable-component-rebuild.md)與[腕端四種試換](../verification/lab-station/wrist-swap/README.md)已對回正式 r4；數位取樣涵蓋兩個原先漏算的 DST 探管子件；[座內截面](../verification/lab-station/wrist-swap/README.md#座體遮擋處的截面)定位了參考探管、偏頸及套筒的端面。
- HMI 參考板的原廠尺寸圖與 STEP 已取回。正式 r4 前框的實際 STL 與舊量測收據的窗孔成品雜湊相同；[兩個外殼截面](../verification/lab-station/28-hmi-mount.md)量得同為 138 × 98 mm 的鎖點，參考 PCB 孔距為 111 × 63 mm，需另核實裝支承。
- [Inspector 的物件名稱篩選](../engineering/pilots.md#inspector-名稱篩選補驗)已以 DST 場景核對搜尋、空結果、恢復及清除選取，功能與回歸測試納入版本控制。
- 三孔的[實物試片控制計畫與原始紀錄範本](../verification/lab-station/27-m3-coupon-test.md)含[工件與支承頂視圖](../verification/lab-station/three-hole-gui/coupon-location.png)，可逐孔核對壓入方向及孔背環墊。[標準埋母圖面與孔壁量測](../verification/lab-station/27-m3-coupon-test.md#埋母圖面與孔周材料)已核對，孔階深度正好位於名目下限。執行人、同批材料、合適量具、試驗資源及抗拔判準仍待確認。
- [整件審查校準](../verification/whole-part-calibration/README.md)已有正常、自然缺損及缺證案例的獨立判讀，原試點完全直抽側板的反例已對回同版線束。腕端獨立計時試用與 Web Inspector 均通過，共用規則已正式採用，見[採用判定](../engineering/pilots.md#採用判定)。
- [工程驗證手冊](../verification/lab-station/15-engineering-playbook.md)提供重跑方式，[交接歷史收據](../archive/2026-11-24-task-16-handoff-record.md)保留過往試驗與產出入口。

### Open failures

治具已從 r12 登錄來源生成，卡匣與固定座各四個定位擋。兩件在四個正裝高度均無材料重疊，四向偏移及三種旋轉反例均有重疊。[候選與逐姿態收據](../../tmp/EC78-DST-r12-定位治具/README.md)。r12 三孔裸件熱頭、手部及入口參考包絡對兩治具的交集均為零。熱頭與入口包絡對工件仍有約 0.000012–0.000020 mm³ 交集，均位於三孔入口面，軸向厚度 0.0000098–0.0000119 mm。後續[原廠 M3 熱頭行程審查](../verification/lab-station/26-m3-hot-tool-stroke.md)已完成三孔同軸壓入與退出。已在既有 GUI 視窗逐孔操作進入、齊平及退出；[三孔影格總覽](../verification/lab-station/three-hole-gui/key.jpg)與[18 張畫面收據](../verification/lab-station/three-hole-gui/receipt.json)可核對本輪操作。手部限於指定包絡，獨立 GUI 試用第二輪 9/9、94 秒、25 操作、作者救援 0。孔口熱印與實物熱裝仍待驗。整機的實印、免修裝配、保持力與載重仍待實測，608 杯座[開檔入口與兩態對照](../verification/model-workflow-pilot/results.md#給使用者看的入口)已對回保存場景及相機，[獨立 GUI 操作與工作復原](../verification/model-workflow-pilot/gui-trial.md)通過原定門檻。

### Next step

由[任務索引](00_INDEX.md#接手)取得目前施工順序。設計假設先核[整機基準](../verification/lab-station/18-system-design-basis.md)及[未知項目](../verification/lab-station/21-unknowns-and-owners.md)。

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
