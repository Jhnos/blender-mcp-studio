# 第 1 格雙腕的單位載荷基準

主責為驗證整機候選兩個腕件的幾何、求解單位與數值收斂。開啟[夾持與施力圖](fixture.png)查看兩個銷孔和施力方向。[整機原生候選](../../../../models/ec78-r7-component-index/contact-review/README.md)提供安裝環境，[應力計畫](../../../../models/ec78-r7-component-index/contact-review/stress-plan.md)說明進入實物資格所需的資料。

## 本輪結果

[數值求解] 最細網格的結果如下。在相同參考材料及指定的 1 N 工況下，DST 端施力面向下位移約為三探頭端的 2.83 倍。實際腕端的探頭位置、重量、鎖付及載荷方向不同。

| 腕件位置號 | 四面體數 | 向下位移 mm | 中段體積加權 P95 應力 MPa | 最後一次細化的位移／應力變化 |
|---|---:|---:|---:|---:|
| EC78-DST-044 | 246,816 | 0.02867 | 0.2057 | 1.52%／0.92% |
| EC78-TRI-036 | 255,690 | 0.01013 | 0.1112 | 1.40%／0.04% |

[懸臂與五層求解收據](results.json)列有每層的受力面積、帶內體積、位移、應力及平衡殘差。懸臂理論柔度為 15.625 mm/N，細網格求得 14.879 mm/N（誤差 4.78%）。末兩次細化均滿足本試點門檻。[表面應力對照](stress-fields.png)用共同色階顯示外表面相鄰元素的應力，0.30 MPa 以上同色；表中的數字採用內部體積帶，與表面圖使用不同取樣位置。

## 數位試件

從已核對來源 SHA 的第 1 格取得 DST-044 與 TRI-036 的腕件本地毫米網格。凍結檔取自[原生重讀三角面收據](../../../../models/ec78-r7-component-index/contact-review/priority-after.json)的同一份表面輸出。用 Manifold 簡化分析用表面，容差 0.001 mm。每次重跑核對原生檔、凍結輸入指紋以及四面體總體積對原生面積分體積，後者相對誤差門檻為百萬分之一。[算例參數](case.json)

[工程假設] 各腕本地 X 為銷軸。固定 C、D 兩個圓柱孔壁的三個平移自由度，M5 孔下半部依三角面積分攤沿本地 −Z 的合力 1 N。模型為均質各向同性線彈性，參考彈性模數 1000 MPa、泊松比 0.30。位移輸出是施力面沿力向的面積加權平均。應力輸出是從 C 到 M5 的本地 Y 距離 45–55% 帶內，以四面體體積加權的 von Mises 第 95 百分位。此帶可以在不同網格重複取樣；孔緣峰值、腕橋圓角路徑及層間失效需分別驗證。

兩腕 M5 孔中心到 C 孔的橫向力臂分別為 44.563 mm（DST）與 34.246 mm（三探頭）。此夾持工況可以比較兩個子模型的線彈性響應。實機透過銷孔間隙、齒面、旋鈕和 M5 預緊傳力，固定整圈孔壁會改變支承剛性。實際載荷、印製材料與層向待 U05／U06 閉環。

## 載荷台帳已取得的幾何量

由原始有向三角面積分，各表面三角形與原點構成有號四面體，以有號體積加權其中心，得腕件本地座標：

| 位置號 | 實心幾何體積 cm³ | 均質假設下的幾何中心 X、Y、Z（mm） |
|---|---:|---|
| EC78-DST-044 | 13.4557 | −2.814、12.725、16.162 |
| EC78-TRI-036 | 13.5349 | −2.723、11.080、17.741 |

質量估算式為體積乘以成件有效密度（g/cm³），結果以克計。殼層、填充、五金及線束各有自己的質量分布。自重工況要用成件質量與重心重新布載。

## 對照自由體圖

[推算] 若另取兩支理想無摩擦銷、各銷只傳力的平面極限，C 與 D 中心相隔 32 mm。本地 −Z 的 1 N 在 C 軸產生繞 X 的力矩，DST 為 −44.563 N·mm，三探頭為 −34.246 N·mm。兩銷須以一對相反的 Y 向力平衡力矩，DST 的力對各為 1.393 N，三探頭各為 1.070 N。兩銷 Z 向反力之和為 +1 N；分配比例須由間隙、支承與接觸剛性決定。數值子模型的整圈固定邊界亦可傳遞力矩，因此兩種邊界的各銷反力應分開解讀。

## 驗算及重跑

矩形懸臂梁長 50、寬 4、高 2 mm，端面施加單位合力，以 Euler–Bernoulli 的 FL³/(3EI) 比對線性柔度。先前粗網格位移相對誤差 17.17%，被 5% 門檻擋下。腕件直接用輸入三角面建立的初版網格亦被支反力檢查擋下。正式算例在每個層級驗算力與力矩平衡，並以連續兩次細化的位移變化 <5%、帶內應力變化 <10% 評估局部收斂。最初三層兩端位移均未過，故追加兩層。體積參數為 TetGen 的要求值，各層以實得元素數紀錄。

Python 3.11，從專案根目錄執行下列命令。求解使用獨立環境，讀取既有幾何，無需重新啟動 Blender。

```bash
case_dir=docs/verification/lab-station/wrist-fea
python3.11 -m venv /tmp/ec78-wrist-fea
/tmp/ec78-wrist-fea/bin/pip install -r "$case_dir/requirements.txt"
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /tmp/ec78-wrist-fea/bin/python "$case_dir/replay.py" /tmp/ec78-wrist-result.json
```

重用 scikit-fem 12.0.2 的線彈性組裝器（BSD）、TetGen Python 0.8.4 的體積網格（包裝器 MIT，底層 TetGen AGPL）及 Manifold 3.5.1 的表面處理（Apache-2.0）。依賴由分析環境另外安裝。這條路直接讀取既有網格；接觸和預緊階段可再評估 CalculiX。盤點採用 blender-mcp-studio、academic-rigor、既有單一 runtime 取證及獨立 Python 求解環境。[scikit-fem](https://github.com/kinnala/scikit-fem) · [TetGen Python](https://github.com/pyvista/tetgen) · [Manifold](https://github.com/elalish/manifold)

需要重畫外表面圖時，在求解命令附加 `--fields /tmp/ec78-fields`，以備有 NumPy 與 Matplotlib 的 Python 執行 `plot_fields.py /tmp/ec78-fields /tmp/ec78-stress.png`。

## 首格整機鉛直施力

[Blender 實測] 現有 runtime 在背景讀取同一候選的 Scene 第 1 格。兩腕局部座標中的世界鉛直向下皆約為 (0, −0.585, −0.811)，與本地 −Z 夾 35.79°。逐項擷取 DST 腕及其具位置號的後代 22 件，三探頭側 19 件。每件三角化網格的各邊均恰有兩個相鄰面。以均質假設求幾何中心，在腕件本地座標中計算中心相對 C 孔中心、M5 軸上基準點的向量與單位重力方向的外積。這六個力臂分量乘以重量（N），可得對應基準點的力矩（N·mm）。[41 件力臂表](load-arms.csv) · [完整座標與來源](gravity-inventory.json)

例如 DST-016 滴管模型在 C 軸的重力力臂分量為 −33.08 mm，TRI-003 EC 探頭為 −32.65 mm。玻璃內腔、液量、電極內構與列印填充都會移動成件重心。表內包含銷與扣片，各件負荷如何傳到 C、D 或 M5 取決於實際支承。機構工程須分別取得成件重量、重心、線束牽引與浸液載荷，再建立完整自由體圖。

[工程工況] 保持原算例的兩孔固定、參考材料、力值與細化門檻，將 1 N 合力沿世界鉛直施加於 M5 孔朝該方向的半圓孔壁。這項對照同時包含受力方向和對應孔壁區域的改變。探頭偏置力矩、腕件自重和實際齒面預緊仍屬後續工況。

| 腕件 | 1 N 沿整機鉛直的位移量 mm | 相對本地 −Z 工況 | 中段 P95 應力 MPa | 末次細化位移／應力變化 |
|---|---:|---:|---:|---:|
| DST-044 | 0.06181 | 2.16 倍 | 0.3015 | 1.60%／1.27% |
| TRI-036 | 0.01745 | 1.72 倍 | 0.1513 | 1.56%／1.28% |

兩端各五層，兩次末段細化均通過原門檻。位移量取施力面沿力向的平均位移絕對值。首格的方向選擇對 DST 的撓度影響較大，後續台架應記錄安裝姿態與實際施力點。[五層鉛直工況結果](gravity-results.json)

在專案 Python 環境中可用既有 Blender socket 更新台帳。求解沿用上節的獨立環境。

```bash
case_dir=docs/verification/lab-station/wrist-fea
PYTHONPATH=. python "$case_dir/capture_gravity.py"
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /tmp/ec78-wrist-fea/bin/python "$case_dir/replay.py" /tmp/ec78-gravity-result.json --world-down
```
