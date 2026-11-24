# Changelog

本專案所有值得注意的變更記錄於此。格式依 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)；
版號依全域 version-management 規範（base36 固定寬度 VXX.XX.XXX；任何修改至少 bump 段3）。

## [Unreleased]

### V01.0Z.000 — 原生來源定位與埋母治具審查

- REST 與 MCP 共用具版本的建模配方，依登錄的原生 SHA、角色、基準面及影格建立 DST 裸件治具。
- 生成後用保存的完整工件檢查十一個靜態姿態。加入初版卡匣擋面干涉的回歸樣本，並保留單件與裝配的獨立視覺審查。

### V01.0Y.003 — 固定 Blender MCP 外掛依賴

- 移除上游外掛的重複副本。安裝腳本固定上游提交，校驗 SHA-256 後才保留下載，並提供啟動腳本預期的 `blender_mcp.py` 安裝檔。

### V01.0Y.002 — 長篇知識文件分卷

- 依版本範圍分卷舊變更記錄，依階段和主題分卷歷史失效案例、工作站交接和 MCP 規格與執行計畫。原入口改為目錄。

### V01.0Y.001 — 專案接手與驗證 5S

- 歸檔原失效案例和工作站交接收據，按機制留下可重用的原因與防線。縮短接手入口並更新專案技能。四項已結案的延後決策移入歷史檔。
- 移除無消費者的 DEFAULT_WORKFLOW、API_HOST、API_PORT、TAILNET_BASE_URL 範例、未使用的 CI 警告模式及重疊的 helper 自測。由 CI 真正分派入口驗證失敗、日誌與執行順序。

### V01.0Y.000 — 版本化建模配方擴充契約

- 共用建模服務可由組裝層注入各配方的基準驗證器、候選窄介面及必驗清冊；REST／MCP沿用同一服務，保留既有杯座行為。空白／重複清冊與未註冊名稱拒絕，待驗不能跳級。
- 工作流保存明確配方契約版本，重建服務後的換版、移除或改項在原生與證據介面前拒絕；歷史無版本資料僅相容已知bearing-cup/v1。獨立審查重現並關閉同名適配器替換漏洞。
- 補記DST r12數位靜態工具／埋母證據及治具設計輸入；實際治具來源契約、原生適配器、真MCP生成、LLM目視與實物資格仍待完成，不將軟體替身測試當新模型驗收。

## 歷史版本

- [V01.0X.01H-V01.0W.000](docs/archive/changelog/V01.0X.01H-V01.0W.000.md)
- [V01.0T.00O-V01.0R.024](docs/archive/changelog/V01.0T.00O-V01.0R.024.md)
- [V01.0R.023-V01.0R.012](docs/archive/changelog/V01.0R.023-V01.0R.012.md)
- [V01.0R.011-V01.0P.006](docs/archive/changelog/V01.0R.011-V01.0P.006.md)
- [V01.0P.005-V01.0J.001](docs/archive/changelog/V01.0P.005-V01.0J.001.md)
- [V01.0J.000-V01.0B.001](docs/archive/changelog/V01.0J.000-V01.0B.001.md)
- [V01.0B.000-V01.03.001](docs/archive/changelog/V01.0B.000-V01.03.001.md)
- [V01.03.000-V01.00.002](docs/archive/changelog/V01.03.000-V01.00.002.md)
- [V01.00.001-V01.00.000](docs/archive/changelog/V01.00.001-V01.00.000.md)
