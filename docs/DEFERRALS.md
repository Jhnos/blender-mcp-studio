# 刻意延後的抽象化

> 回導航 [[README]] · 相關 [[01-architecture]]、[[KNOWLEDGE]]

這裡記的**不是**違規（違規要當場修）。這裡記的是「明知可以再抽象，但現在刻意不做」的
決定——每一條都必須寫明**在等什麼**，以及**什麼條件一到就該動手**。沒有觸發條件的
延後就是技術債，不該寫在這裡。

狀態：`deferred`（等待中）→ `due`（觸發條件已成立）→ `done`（已處理）。

已結案的 D-001、D-002、D-004、D-008 見[延後決策歷史](archive/2026-11-24-resolved-deferrals.md)。

---

## D-003 · `PreviewStage` 的 `react-hooks/refs` 定點豁免

**狀態**：`deferred`（2026-09-05 記錄；2026-09-09 重新評估——三個觸發條件都未成立：`ExportPanel` 仍用 `useImperativeHandle`、`eslint-plugin-react-hooks` 仍是 ^7.0.1、`react-hooks/refs` 的豁免在 `web/src` 只有這一處）

**現況**：`web/src/components/PreviewStage.tsx` 的 `commands = useMemo(...)` 帶一行
`eslint-disable-next-line react-hooks/refs`。被豁免的是 `openPrintReadiness` 與
`rerunPrintReadiness`——它們讀 `exportPanelRef.current`，而 `createStudioCommands`
在 render 期被呼叫。

**為何判定安全**：`createStudioCommands` 只是把這些 callback 存進
`CommandDefinition.run`，**從不呼叫它們**；ref 是在使用者執行指令時才被讀取。

分析器中途停止曾掩蓋這處豁免，見[程式契約與驗證](LESSONS_LEARNED.md#程式契約與驗證)。

**觸發條件（任一成立就升為 `due`）**：
- `ExportPanel` 不再用 imperative handle（改以 props/state 驅動開啟與重跑）；或
- `react-hooks` 規則支援「這個函式只儲存不呼叫」的標註；或
- 同樣的豁免需要出現在**第二個**元件（代表這是模式問題，不是單點例外）

**目前的防護**：豁免是定點的（`eslint-disable-next-line`，不是整檔關閉），且
理由寫在程式碼旁供 review。

---

## D-005 · 無銷關節的抽象層（`JointStyle`）

**狀態**：`deferred`（2026-09-08 記錄，使用者裁決）

**現況**：`FingerLinkSpec` 是「有銷」形狀（`pin_diameter_mm`、`bearing_*`）。先例查證
（`100_fingers` 活動鉸鏈、`RoninHand` 原地列印，見 `docs/hand-framework/v9-references.md`）
證明銷不是必需品。

**為何不建**：活動鉸鏈靠**疲勞**失效，那是材料性質，本專案的幾何契約量不到——為一個驗不了的
東西設計介面是投機的泛化。目前只有兩個有銷實作，沒有第二種關節型式可以逼出正確的抽象。

**觸發條件（任一成立就升為 `due`）**：
- 出現**第三種**連桿（任何無銷型式）；或
- `docs/hand-v3/v6b-coupon.md` 的試片量到 2 mm 銷孔公差不可達。

**目前的防護**：`docs/hand-framework/00-context.md` 的「明確不做」；本條。

---

## D-006 · 床身尺寸成為實例欄位

**狀態**：`due`。原觸發條件已出現，Creality K1C 的契約使用 220 × 220 mm 床面。

**現況**：手部規劃的 `pack()` 可接床面邊長，手部實例仍沿用預設 256 mm。通用切片流程已有獨立印表機目錄與所選機器的刀路包絡檢查。

**待處理**：手部實例若接入印表機選擇，將所選床面接到規劃與驗證契約。保留既有已發布包的名目排版與回歸基準。

**目前的防護**：`layout_fits_bed` 用兩條獨立路徑量佔地並要求一致。

---

## D-007 · 活動鉸鏈的疲勞驗證方法

**狀態**：`deferred`（2026-09-08 記錄）

**現況**：不存在。幾何契約只量幾何。

**觸發條件**：D-005 成立。

**目前的防護**：無；這是刻意留白，不是遺漏——`docs/hand-framework/v1-scope.md` 的範圍外表寫明。

---

## D-009 · `ObjectListNode` 的 `react-hooks/set-state-in-effect` 定點豁免

**狀態**：`deferred`（2026-09-09 記錄）

**現況**：`web/src/mdr/nodes/ObjectListNode.tsx` 的 `useEffect(() => { void refresh() }, …)` 帶一行
`eslint-disable-next-line react-hooks/set-state-in-effect`。被豁免的是「掛載與場景變動時非同步抓
物件清單再 `setState`」——setState 發生在 `await` 之後，是與外部系統同步的 effect，不是級聯 render。
理由寫在程式碼旁；本條讓它在 DEFERRALS 也看得見（與 D-003 同類：定點豁免不得只活在程式碼裡）。

**為何不動**：正解是把資料抓取交給 query hook（TanStack Query 一類）或 React 19 的 `use()`；為一個節點
引進資料層是抽象投資，目前只有一處。

**觸發條件（任一成立就升為 `due`）**：
- 第二個 MDR 節點需要同樣的豁免；或
- 專案引進資料抓取 hook 層；或
- `react-hooks` 規則能辨認「await 之後的 setState」。

**目前的防護**：豁免是定點的；`web/src` 的 lint 是硬自動檢查，任何新增的豁免都會在 review 的 diff 裡。
