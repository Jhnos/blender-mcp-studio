# 已結案的延後決策

目前待處理項目見[刻意延後的抽象化](../DEFERRALS.md)。以下保留決策與完成收據。

## D-001 · `scene_operations` 保留自己的一份 narrowing

**狀態**：`done`（2026-09-09；2026-09-05 記錄）——`BlenderPort` 改回傳 typed DTO（`scene_summary`／`object_details`／`viewport_screenshot`），
解碼搬到 `src/adapters/blender_scene_decoding.py`，截圖的暫存檔搬到 `src/adapters/viewport_capture.py`；use case 裡再沒有任何 narrowing，
`test_the_use_case_decodes_nothing` 釘住。訊息逐字保留，REST 的 422 detail 不變。

**現況**：`src/core/use_cases/scene_operations.py` 有 `_require_mapping`／`_require_str`／
`_require_int`／`_require_bool`／`_require_sequence`，與 `src/adapters/blender_response.py`
的謂詞邏輯重複；訊息措辭也幾乎相同。

**為何不合併**：`src/core/**` 目前**不 import 任何 `src.core` 以外的東西**。讓它去 import
`src/infrastructure/narrowing.py` 會打破這個純度，而純度是這個專案分層規則裡最容易驗證、
也最容易一旦破例就回不去的一條。兩害相權，留一份重複比開一個向外的口子好。

**真正的根因**：`BlenderPort` 回傳的 `ToolResult.output` 型別是 `object`，所以**解碼外部
系統的方言這件事被推給了 use case**。narrowing 重複只是這個設計的症狀。正解是讓 port
回傳 typed DTO，由 adapter 負責解碼——那是一個獨立的 task，不是重構的順手工。

**觸發條件（任一成立就升為 `due`）**：
- `BlenderPort` 的契約改為回傳 typed DTO；或
- 出現**第三份**同樣的 narrowing 實作；或
- `date >= 2026-12-01`（屆時重新評估這個延後是否還划算）

**目前的防護**：`scripts/check_container_narrowing.py` 涵蓋這些位置，兩處帶
`narrow-ok:` 說明它們誠實重建了型別；`tests/unit/scripts/test_check_container_narrowing.py`
確保這個閘門本身沒有盲區。

---

## D-002 · `_run_undo_redo` 之外的裸 `except Exception`

**狀態**：`done`（2026-09-09；2026-09-05 記錄）——`ExternalServiceError`（`VisionAnalysisError`／`TextTo3DError`）
由 vision 與 text-3D adapter 在邊界拋出，`api/main.py` 對映 502；`vision.py`／`pipelines.py`／`generate3d.py` 的四個整包
`except Exception` 刪除，pipeline 內的 Blender 斷線現在是 503 而非 500。`test_routers_do_not_translate_arbitrary_exceptions`
以預算棘輪擋住回流。2026-09-09 續：LLM adapter 也在邊界翻成 `LLMProviderError`（502）／`LLMConnectionError`（503），
use case 不再把一切包成「LLM chat failed」；`chat.py` 剩兩處是 WebSocket 每輪的錯誤幀（Starlette 的例外中介層不管 WS），
`ws_manager.py` 兩處是背景迴圈守衛——都在預算裡，只能往下。

**現況**：`api/routers/vision.py`、`pipelines.py`、`generate3d.py` 仍有
`except Exception → 500` 的整包捕捉。

**為何不動**：它們攔截的是 LLM／text-3D／pipeline 這些**外部服務**的任意例外，目前沒有
對應的 domain error 型別可以取代。硬改成讓例外傳播會把未分類的 500 變成未分類的 422，
那不是改善，只是換一種說謊方式。

**觸發條件**：`LLMPort`／`Text3DGenerationPort` 定義出自己的 domain error 型別時
（屆時可比照 `BlenderConnectionError` 註冊到 `api/main.py` 的 handler）。

---

## D-004 · V1／V2／V6 的契約進 `ci.sh --real`

**狀態**：`done`（2026-09-09；2026-09-08 記錄、同日觸發——手契約三條閘門首跑合計 8 s）

**現況**：全部 13 份非手契約（V1、V2、V6，加上沒有包的 V4/V5 `inset_hinge*`、`hollow_side_hinge`，
含三份走 `mesh_probe_verify_real.py` 的 probe）都在 `ci.sh --real` 裡，依文件記載的場景重用順序；
真機各跑一次全過，合計約 59 s。`test_real_ci_runs_every_contract` 釘住：`contracts/` 下任何一個檔案
沒被 `--real` 跑、跑錯 checker、或 `--skip-generate` 前面沒有同產生器的生成，都紅。

**為何不一起接**：每份契約要在常駐 Blender 裡重建模型；四份加進來的秒數沒量過。
凍結交付物另有位元組層的包測試（`test_versioned_*_print_package.py`）在每次 CI 保護。

**觸發條件（任一成立就升為 `due`）**：
- 動到 V1／V2／V6 任一產生器；或
- 手契約閘門首跑實測 < 10 分鐘（`docs/hand-framework/v8-results.md` 的計時表）。

**目前的防護**：包測試逐位元組重讀 `models/octopus-hand-v1|v2/`、`models/biaxial-hinge-v6/`。

---

## D-008 · 發布 `models/hand-compact/`

**狀態**：`done`（2026-09-08 記錄；2026-09-09 觸發並完成，V01.0R.000）

**結果**：使用者對三張渲染圖 Lane B 通過（2026-09-09「三張圖可以」）。`publish_print_package.py --package
hand-compact` 從 `tmp/hand-compact/` 發布五個 STL、blend、三張圖到 `models/hand-compact/`，manifest 記 sha256
與面數／尺寸；`test_hand_compact_print_package.py` 逐位元組對照，README 的尺寸、件數、可達性、靜止淨距由規格
機器對照;`ci.sh --real` 從此每次重生成並與包差分（面數在碎片預算內、尺寸 ±0.1）。發布後第一跑就被差分抓到
整手 48240 ≠ 48244——不是包錯,是 exact boolean solver 輸出順序不定、cleanup 門檻把它變成每零件 ±2 面;預算由規劃推導（v3 FF-18）。

**當時的現況**：精簡實例已註冊、契約由規劃生成並在真機 20/14 全過（2026-09-09），`PACKAGES` 已登錄，
三張渲染圖已交使用者；`models/hand-compact/` 不存在，直到使用者裁決。

**為何不發**：與 V3 同規則——發布前要有使用者對三張渲染圖的 Lane B 驗收
（像不像手、握姿順不順、針筒好不好推）。

**觸發條件**：使用者 Lane B 驗收通過。

**目前的防護**：`test_hand_compact_print_package.py` 逐位元組對照發布的包；`ci.sh --real` 的差分重生成後比對。

---
