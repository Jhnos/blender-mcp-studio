# 正式 MCP 試點收據與判讀

> 主責：MW-01～06的本輪結果及範圍。規格與來源：[README](README.md)／[來源與基準](trial-input.json)。測試記錄不是跨產品認證。

2026-11-22，正式Tailnet服務的Streamable HTTP MCP（地址依[SSOT](../../10-runtime-ssot.md)），同一AppRuntime／SQLite狀態亦由REST讀回相同。workflow `acc21f1e574946a1813846f720fd1a44`：revision 12，`static_reviewed`。**本候選數位單件／靜態圖證與 608 獨立 GUI 操作均已通過。物理資格仍待驗；共用規則正式採用依跨試點結論。**

## 給使用者看的入口

- [原生候選 .blend](../../../data/runs/acc21f1e574946a1813846f720fd1a44/native-execution/candidate.blend)，93,194 bytes，SHA `18e616dffb2693023b4242af10b830a8087288fab48a1bc8e06bcf54de7038ba`。亦可由MCP資源 `run://acc21f1e574946a1813846f720fd1a44/native-execution/candidate.blend` 下載，實際下載bytes已驗相同SHA。
- 候選只有場景 `Model workflow 91de56a3aa6d4f47942f6292221d1611`，保存於第 **1** 格。首次試用時在既有 Blender 視窗開啟候選。若工作檔含未儲存編輯，先保全並確認可還原，才換檔。
- 將游標移到 3D 視窗，點「檢視 → 攝影機 → 使用中攝影機」或按數字鍵盤 0。可見杯口及坐入其中的軸承參考環。要自由轉看，選 Outliner 中名稱結尾為 `_holder` 的杯座，再將游標移回 3D 視窗，選「檢視 → 框選所選物件」（Frame Selected），以中鍵拖曳環繞。點 `MW_2474be21694f_bearing_reference` 右側的眼睛，確認只剩杯座、內腔與底孔；再點一次，確認參考環復位。若眼睛圖示太小，也可以先在 Outliner 點選參考環名稱，把游標移到 3D 視窗，按 H 隱藏、Alt+H（Mac 為 Option+H）恢復。開檔若只看到背景，將游標移到 3D 視窗按 Home 框選全部，或由「檢視」選單切換使用中攝影機。先看底部目前影格讀數；已是第 1 格可直接檢查模型。
- [同一保存相機下的兩個預期畫面](entry-camera.jpg)取自第 1 格的隔離副本，藍／金配色只用於辨件。對保存檔的直接讀回顯示，檔內包含場景與相機，沒有保存視窗、工作區或畫面配置，實際沿用工作區開檔時初始畫面只見背景，切到使用中攝影機後可見金色杯座與灰色參考環。[實際操作畫面](gui-trial.jpg)[場景及相機讀回](entry-readback.json)
- [單件斜視](../../../tmp/model-workflow-pilot/run-03/09-part-evidence-14.png) · [底面](../../../tmp/model-workflow-pilot/run-03/09-part-evidence-12.png) · [靜態配對](../../../tmp/model-workflow-pilot/static/static-14.png) · [配對底面](../../../tmp/model-workflow-pilot/static/static-12.png)。圖為frame 1的略傾正交視角，不是精確工程六視圖。

## 需求對照與量化

| 項目 | 實際結果／證據 |
| --- | --- |
| MW-01 先查 | [讀檔/網路] LLM查NSK尺寸、NSK配合原理、BOSL2文檔/raw source/授權、repo原生隔離／lease。SKF動態空頁及NSK計算頁404不算已讀；[輸入](trial-input.json)有具名限制和設計選值，不搬EC78規格 |
| MW-02 缺資料 | [實測-MCP] research前build、缺width的basis、過時revision三例拒絕；前三者發生於任何生成前。收據`tmp/model-workflow-pilot/run-03/02、04、06`開頭檔 |
| MW-03 不跳級 | [實測-MCP] 只有幾何檢查通過仍停part_review；提前static、無observation提交、錯native SHA、漏criterion、同context假獨立、motion階段六例均拒絕。最後者未跑動作；本服務無切片階段。pending/fail不進階、圖片在閱讀後被換掉等反例另由單元測試覆蓋，沒有把單元例冒充真機例 |
| MW-04 LLM審查 | [實測-LLM] 單件8視角、靜態8視角，兩上下文各實看全部；4/4適用criteria有primary+independent與具名圖，0筆關鍵分歧未解。看圖後才用原始面資料區辨暗線／孔口／遮擋。完整[單件獨立答卷](independent-part.md)、[靜態獨立答卷](independent-static.md)、[四份審查收據](review-receipt.json)；不是已知缺陷族召回率校準 |
| MW-05 不擾動 | [實測] 原Blender PID 82975前後相同，一個現有runtime；原生callback雙次隔離scene的snapshot（含工作frame/window/view）及獨立original_state均相同，工作scene仍`01 整機靜態回裝｜第1格`、182物件。native保存後重讀，16圖一次取證供兩上下文，沒有切工作scene／另開窗／重啟Blender／動作／切片。只更新API服務 |
| MW-06 能開能試 | 保存檔與 MCP 資源一致。首次開檔成功；修訂入口及輸入方式後，獨立驗證者在原門檻內完成 GUI 操作，工作副本回到 A41。[四輪試用與復原](gui-trial.md) |

所有本試點的必需尺寸6/6有來源或明示設計理由，16/16圖綁同一native SHA；0個必要來源欄位未知時強行生成。物理材料、製程、實物公差、承載均明列未知，不能升成物理合格。

## 靜態判讀與量測界線

[實測-LLM] 暗色壁底線為凹邊顯示，斜視窄弧孔／上視半圈暗弧為遮擋；上下反視與完整同心環面支持，不是破口。灰色件是外包絡，沒有聲稱真實軸承內部；兩件同軸、上緣細隙、頂面齊平。就座被遮住，**不是畫面直接看見接觸**；原始完整環面共面及徑向重疊佐證本次靜態。

[實測-座標] 腔22.4、包絡OD22／ID8／寬7、杯外徑28.4／高10／底3／壁徑向3／底孔9 mm；就座及頂面偏移0 mm（0.0001 mm輪廓讀數精度，不是實物精度）。頂點徑向間隙0.2 mm；[推論-規則96分段] 面法向約0.199893 mm。8 mm內孔對9 mm底孔造成內緣半徑4..4.5 mm懸露，不能外推為運轉環支承合格。齊平也不代表實體方便手拔；尖銳理想邊未證接觸安全或耐久。

## 重跑與保存

原圖雜湊、視角、frame、隱藏項及同源前後指紋：[證據索引](evidence-index.json)。原生[執行身分](receipt-pending.json)／[完成與還原](receipt-terminal.json)／[ack](receipt-acknowledged.json)；private program不公開，raw PNG及完整協定收據留本機`tmp/model-workflow-pilot/`、原生在正常`data/runs/`，均不塞Git。

先讀技能並實際完成查證，更新具名輸入後，從乾淨checkout用既有已連線的runtime跑（不可另起Blender）：

```bash
python scripts/verify/model_workflow_mcp_trial.py --endpoint <本機SSOT正式MCP網址> --output tmp/model-workflow-pilot/<新輪次>
```

driver會建立新case，重跑缺查閱／缺width／舊revision／提前static四個公開反例，生成並取回單件PNG後**停下等LLM審查**。依工具契約用`--tool <具名工具> --arguments <JSON檔>`取證及提交真實判讀；不得自動填pass。獨立初判先收規格與同批圖片。已開始而中斷時先查case及journal，不重送build。

TDD：research前build及image改檔反例都實際看見RED，再修至GREEN；新增10個針對性測試含實際FastMCP、REST共用狀態與SQLite CAS。`scripts/ci.sh` T1/T2全過；未跑會涉及新Blender／動作／切片的`--real`或`--all`。首次driver序列化錯誤與API就緒前502保留在本機log，未啟動Blender生成；其後唯一實際生成case即本case，沒有盲目重送callback。
