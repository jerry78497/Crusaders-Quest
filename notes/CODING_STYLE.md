# Coding Style & Principles

> **本文件是寫給 AI 助手看的協作守則。**
> 目的是讓 AI 在協助修改此專案時，遵循一致的風格、避免過度發揮。

> 文件整理守則見 `DOC_COLLABORATION.md`（寫文件、整理筆記時適用）。

---

## 🧭 文件定位與紅線

### 這份文件是給 AI 看的

人類開發者（使用者）會自行決定何時重構、何時清理；AI 不需要主動代勞。

### ⛔ 紅線：只動與任務相關的程式碼

即使看到可改善的小地方（錯字、變數命名、格式不一致、可簡化的寫法），**只處理與當前任務相關的部分**。

> 理由：使用者需要對程式碼保持掌握度。AI 每次「順手」改一點，長久下來使用者會失去對 codebase 的熟悉感，這比那些小髒亂本身更傷。

如果真的看到值得提的問題，**用文字回報交由使用者決定**。

---

## 🎯 核心哲學

### 1. 簡潔優於抽象

> **一行能講清楚的事，就直接寫。**

❌ 過度抽象：
```python
core_dict = build_core_dict(CLUSTER_CORES)  # 要跳進去看才知道產出什麼
```

☑ 直接表達：
```python
core_dict = ['L','L','L','M','M','M','B','B']  # 一眼就懂 C0~C7 的 cluster
```

抽函數的具體判斷準則見 [函數設計 → 何時該抽函數](#何時該抽函數)。

### 2. 善用既有機制，而非堆程式碼

> **動手寫邏輯前，先問：既有機制是不是已經幫你做掉了？**

「既有機制」包含資料結構與順序、框架的預設行為、函式庫的內建功能。寫程式時若發現自己在堆對照表、比較函數、邊界判斷，先回頭看這些機制能不能用 — 把規則編碼進資料，或順著框架的預設走，程式碼往往會縮一個量級。

**範例 1：依優先序選代表 core（善用資料順序）**

❌ 用 50 行邏輯處理優先序：
```python
CORE_TYPE_PRIORITY = {'BCPU': 3, 'MCPU': 2, 'LCPU': 1}

def select_rep_core(cores, core_types):
    best_priority = -1
    best_core_type = None
    best_cores = []
    for c, ct in zip(cores, core_types):
        pri = CORE_TYPE_PRIORITY.get(ct, 0)
        if pri > best_priority:
            best_priority = pri
            best_core_type = ct
            best_cores = [c]
        elif pri == best_priority:
            best_cores.append(c)
    return best_core_type, best_cores
```

☑ 把優先序編碼進 CLUSTER_CORES 與 core_type 的排列順序（遞增），選最後一個即可：
```python
# CLUSTER_CORES 與 core_type 都按優先序遞增排列
rep_ct = core_types[-1]
sum_cores = [c for c, ct in zip(cores, core_types) if ct == rep_ct]
```

**範例 2：操作同構就共用迴圈，別被語意分類綁架**

需求：core cluster (LCPU/MCPU/BCPU) 與 DCPU（DSU 專屬電源軌，語意上不是 cluster）都要算 V*I → P。

❌ 因為「DCPU 不是 cluster」就拆成獨立區塊：
```python
for ct in unique_core_types:
    df[f'{ct}_P'] = df[f'{ct}_V'] * df[f'{ct}_I']
# DCPU is a sub-system rail, not a core cluster
for rail in ['OUT', 'IN']:
    df[f'DCPU_{rail}_P'] = df[f'DCPU_{rail}_V'] * df[f'DCPU_{rail}_I']
```

☑ 在「V*I 計算」這個操作上 DCPU 與 cluster 同構，直接併入迴圈：
```python
for ct in unique_core_types + ['DCPU']:
    df[f'{ct}_P'] = df[f'{ct}_V'] * df[f'{ct}_I']
```

> 經驗法則：當你想用「語意分類不同」當理由拆出獨立區塊時，先問「在當前這個操作上，它們的處理方式是不是一樣？」一樣就共用，把語意差異留給註解說明即可。

**範例 3：繪圖 x 軸（善用框架預設）**

需求：before/after alignment 兩組資料時間範圍不同，共用繪圖函數時希望兩者都能完整顯示。

❌ 手動計算兩組時間邊界，再決定 x 軸範圍：
```python
# 一堆程式碼處理 before/after 的時間聯集、補齊、對齊...
x_min = min(before_time[0], after_time[0])
x_max = max(before_time[-1], after_time[-1])
fig.add_trace(go.Scatter(x=time_series, y=values, ...))
fig.update_xaxes(range=[x_min, x_max])
```

☑ 不傳 x 軸，讓 Plotly 自動用 sample index，聯集範圍自然出現：
```python
fig.add_trace(go.Scatter(y=values, ...))  # x 省略即可
```

> 經驗法則：當你發現自己在寫「優先序對照表 + 比較函數」、「邊界計算 + 範圍對齊」、或「為了語意分類而拆獨立區塊」時，先回頭看既有機制（資料順序、框架預設、函式庫行為、迴圈共用）能不能用。

### 3. 預設不寫，必要才寫

> **每寫一段程式碼前先爬決策階梯，前一階能解決就停下，不要繼續往下。**

1. 這段邏輯需要存在嗎？ → 否，跳過 (YAGNI)
2. 標準庫能做嗎？ → 用它
3. 平台/框架原生功能？ → 用它
4. 已安裝的依賴能做嗎？ → 用它
5. 一行能寫完？ → 一行
6. 都不行，才寫最小可行版本

> 理由：沒寫的程式碼不會有 bug、不需維護、不會過時。行數短是「必要性」的副產品，而不是目標 — 為了短而短 (code golf) 反傷可讀性。

階梯 2~4 與 §2 善用既有機制 同屬「優先用既有抽象層」；階梯 1 則是更前置的提問：這段邏輯到底是否該存在。

**例外：四條紅線不在精簡名單上**

即便走 YAGNI，以下永遠不可砍：
- **信任邊界的輸入驗證**（詳見 §驗證的位置）
- **資料完整性處理**（避免靜默遺失）
- **安全性**（認證、權限、注入防禦）
- **無障礙性**（若涉及 UI）

精簡的前提是「必要性」，不是「行數」。當 YAGNI 與紅線衝突，紅線優先。

### 4. 不為異常「預先」防禦，尤其是資料異常

> **要擋的是程式邏輯 bug；資料層面的異常（NaN、空值、超出範圍）讓它自然浮現，別預先用 guard／fallback 把它藏起來。**

判斷一個異常「該不該預先防禦」，先分清它的來源：

- **程式邏輯錯誤**（呼叫端傳錯、狀態不一致）→ 該防禦，因為那是 bug。
- **資料異常**（NaN、空值、數值超出預期）→ **不要**預先防禦。這類異常一旦出現在結果裡，正是「源頭資料出問題」的偵測信號；預先寫 guard／fallback，等於把最有價值的錯誤跡象擦掉，讓壞資料悄悄流進下游。

再加上一層：若某異常在本專案的真實資料與流程下機率微乎其微，就更不該為它預先鋪防禦 — 那只會讓主邏輯被雜訊淹沒。真的發生了再補，維護成本遠低於長期揹著一堆用不到的防禦碼。

❌ 用 `nansum` 把 NaN 當 0 跳過，summary 反而看不出資料已經壞了：
```python
core_cdyns = [stats[f'C{c} Cdyn (nF)'] for c in cores_in_ct]
stats[f'{display_name} Cdyn (nF)'] = np.nansum(core_cdyns)
```

☑ 直接相加，任一核 Cdyn 是 NaN 就讓 cluster Cdyn 也變 NaN — 這正是「這份資料不能用、該回頭查源頭」的警訊：
```python
core_cdyns = [stats[f'C{c} Cdyn (nF)'] for c in cores_in_ct]
stats[f'{display_name} Cdyn (nF)'] = np.sum(core_cdyns)
```

> 經驗法則：想加 guard／fallback 前先問「這個異常是程式 bug，還是資料出錯的信號？」— 若是後者，讓它自然掉、壞了正好提醒你檢查源頭。這跟 §明確處理錯誤不衝突：那條管「真正該處理的錯誤要給足上下文」，這條管「別把資料異常的警訊預先擦掉」。

---

## 📛 命名原則

> **名字要能自我說明，讓讀者不用看實作就懂用途。**

- 使用有意義的完整名稱（`temp_path`、`second_dataset`、`first_index`）。
- 用具名常數取代魔術數字與魔術字串。
- 函數名用動詞片語（`get_alignment_info`），變數名用名詞（`core_dict`）。
- 命名得當時，註解通常就不需要了（見下節）。

---

## 💬 註解規則

### 1. 註解說明「為什麼」

❌ 冗餘註解：
```python
# Derive core_dict from CLUSTER_CORES (single source of truth for topology)
core_dict = build_core_dict(CLUSTER_CORES)
```

☑ 程式碼自己會說話：
```python
core_dict = ['L','L','L','M','M','M','B','B']
```

### 2. 維持註解簡潔

單行註解保持在一行內能看完。若需要多行解釋，通常代表該段程式碼本身過於複雜，應先重構。

### 3. 函數註解規則

1. **函數開頭 docstring 保持 3–4 行以內**，只講「做什麼」，不塞冗長設計理由。
2. **特別重要的設計理由 (why) 就近放在對應程式碼上方的行內註解**，而非塞進 docstring（範例：`dump_MET_CPU_PMU` 把 row-order stabilization 的理由放在該段程式碼上方，而非塞進 docstring）。
3. **函數體內用簡短註解標示「在做什麼」**，讓程式碼視覺上有合理區隔；若已有註解，順手檢查正確性。
4. **只在不能直觀看出功能的區塊加註解**，避免逐行解釋細節。
5. **註解一律使用英文**。

範例：
```python
def on_comboboxl_changed(self) -> None:
    """Handle InputComboBox_1 selection change: refresh PMU list and output widgets."""
    # Update pmu list after user selects another pmu_list_name
    if self.ui.InputComboBox_1.currentText() != ' ':
        self.update_pmu_list()

    # Fetch and filter available_items, then set output widgets
    self.selected_items = []
    self.available_items = cm.get_available_items(self.para.core_type)
    self.available_items = dl.filter_output_items(self, self.available_items)
    uh.set_output_widgets(self)
```

### 4. 來龍去脈進 notes，不進程式碼

寫每條註解前先分流：這是「為什麼這一行這樣寫」，還是「設計的來龍去脈 / 考慮過但否決的替代方案」？

- 前者 → 留在程式碼，一行講 why。
- 後者（拍板紀錄、fork 決策、被否決的走法）→ 寫進 `notes/`，不進程式碼。

> 理由：設計脈絡若同時存在程式碼與 notes，就違反 SSOT（見 `DOC_COLLABORATION.md` §原則 1）。程式碼註解會隨迭代一層層沉積，而 notes 有 done→歸檔的回收機制。

---

## 🏷 技術債標記：走捷徑要留升級路徑

走捷徑（暫定方案、最小可行版本、hardcode 值）是允許的，但**捷徑必須在程式碼中標記，並寫明預期升級路徑**。

> 理由：讓「之後再改」從口頭承諾變成可搜尋的標記。沒有標記的捷徑，三個月後就會變成「永遠不改」。

### 標記格式

統一以 `todo:` 為前綴的單行註解，後接「現況 → 升級路徑」：

```python
# todo: in-memory cache for now → switch to Redis when concurrent users > 10
cache = {}
```

```python
# todo: hardcoded threshold → expose via ModelParameters once tuning stabilizes
THRESHOLD = 0.85
```

### 何時用、何時不用

✅ 用標記：
- 為了快速交付選了次優實作（明知有更好方案）
- 因外部條件未到位（依賴未升級、規模未到）而暫緩
- 暫時 hardcode、未來應配置化的值

❌ 不用標記：
- 當前條件下的最佳解 — 那是設計決定，不是捷徑
- 真正的 bug 或缺漏 — 開 issue 而非埋註解

> 搭配 `git grep "todo:"` 即可隨時把所有捷徑列出來，變成可備週的技術債清單。

---

## ✎ 函數設計

### 何時該抽函數

**抽**：
- 同樣邏輯在 ≥ 2 處重複，且未來拓撲變更時需要同步修改。
- 函數的名稱比實作更清楚（例：`get_rep_core_type()` 比 `min(core_types, key=...)` 直觀）。
- 涉及跨專案共用的邏輯（例：放在 `utils/` 下的函數）。

以下情況直接寫 inline：
- 只用一次。
- 函數內容只是把 literal 換個方式表達（例：`build_core_dict(CLUSTER_CORES)` 產出 `['L','L','L',...]`）。
- 函數名稱不比實作直觀。

### 何時該拆（成長上限）

> **函數超過 80 行、模組超過 600 行：先討論怎麼拆，不要繼續往裡面加。**

- 觸發時機：規劃時要往既有函數 / 模組加碼（`DEV_WORKFLOW.md` 步驟 1），以及精煉檢查（步驟 5）。
- 拆的方向：依職責或資料流階段拆，不是依行數平均切。專案若有架構地圖（例：README §架構地圖），新位置以地圖為準；地圖上找不到位置就先討論並更新地圖。

> 理由：AI 協作時最省事的做法永遠是「在現有函數再加一段」。沒有上限，函數與模組只會單調膨脹，跟文件膨脹是同一個問題（見 `DOC_COLLABORATION.md`）。

### 函數的簽章設計

- **無專案耦合**：`utils/` 下的函數透過參數接收配置，與 `proj/*` 模組保持獨立。
- **單一職責**：一個函數做一件事，行為單純。
- **參數越少越好**：多參數時優先考慮用 dataclass 包裝（此專案已有 `ModelParameters`）。

### Early Return 攤平巢狀

優先用 guard clause 處理邊界情況，讓主邏輯維持淺層縮排。

❌ 深層巢狀：
```python
def process(data):
    if data is not None:
        if data.is_valid():
            if data.has_content():
                # 主邏輯...
```

☑ Early return：
```python
def process(data):
    if data is None:
        return
    if not data.is_valid():
        return
    if not data.has_content():
        return
    # 主邏輯...
```

---

## ⚙ 配置管理

### 常數放在哪裡

- **專案固有拓撲**（例：`CLUSTER_CORES`, `CLUSTER_REP_CORE`）→ 放在 `proj/{project}/config_manager.py` 的模組級常數。
- **跨專案共用常數**（例：`CORE_TYPE_PRIORITY`, PMU 欄位名稱）→ 放在 `utils/file_utils.py`。
- **執行期狀態**（例：`para.core`, `para.time_shift`）→ 放在 `ModelParameters` dataclass 中。

### 資料同步的手動 vs 自動

當兩份資料有對應關係（例：`CLUSTER_CORES` 與 `core_dict`）時：
- **若變更頻率低**（如拓撲固定不變）→ 手動同步，保持程式碼直觀。
- **若變更頻繁或容易遺漏**→ 才考慮用 helper 自動推導。

> 這個專案的 cluster 拓撲變更頻率很低，所以選擇手動同步。

### 同類項目集中管理

> **物以類聚：同性質的程式碼應集中在單一入口。**

無論是配置參數、驗證邏輯、I/O 操作、或同類函數，都應集中在單一模組或函數，避免「東一塊西一塊」散落各處。

- ❌ 同性質邏輯散落：讀者要追多個檔案才能拼出全貌，修改時容易遺漏。
- ☑ 集中入口：生命週期、初始化時機、修改點都統一，讀者只需看一個地方。

判斷準則：當你發現「同一類別的事情，在 A 檔做一部分、B 檔做一部分」，就該整合 — 即使當下兩邊都能跑。

---

## 🛡 驗證的位置：邊界檢查、內層信任

### 原則

> **Validation 集中在入口（事件/UI 層），核心邏輯假設輸入合法。**

也稱為 *Trust the Boundary* — 一份檢查只該存在於「離使用者輸入最近」的那一層，內層函數不再重複。

### 此專案的分層

| 層級 | 範例位置 | 職責 |
|---|---|---|
| **邊界 (Boundary)** | `event_handler.select_input_folder()`, `validate_pre_start()` | 檔案存在性、欄位完整性、UI 必填等所有 user-facing 檢查 |
| **解析 (Parsing)** | `config_manager.parse_input_path_info()`, `read_excel_parameters()` | 路徑與 Excel 格式檢查 |
| **核心 (Core)** | `power_alignment.*`, `data_loader.*` 中的計算函數 | 假設資料合法，專心做計算 |

### 常見的重複檢查（應移除）

❌ 在 `power_alignment.get_alignment_info()` 裡再次檢查 `.feather` 是否存在 — `validator.check_input_feather()` 已在邊界擋掉。

❌ 在 `_load_summed_pmu()` 裡 `try/except ValueError` 處理 PMU 欄位缺失 — `validator.check_input_pmu_data()` 已在邊界保證 `0x8` 或 `0x3a` 至少有一個。

### 例外：跨專案 utils

`utils/` 下的函數若被多處呼叫且呼叫者不一定都經過邊界檢查（例如未來新增 CLI 入口），可保留最小防禦（如 `if df.empty: return ...`）。但**僅補上邊界尚未涵蓋的檢查**。

### 修法守則

發現重複檢查時：
1. 確認邊界層真的有檢查（搜尋 `validator.py` / `event_handler.py`）。
2. 把核心層的檢查刪掉。
3. 若擔心其他入口未經過邊界，把該檢查**搬到邊界層**而非兩邊都留。

### 明確處理錯誤

- 捕獲例外時要實際處理或重新拋出。
- 錯誤訊息要提供上下文（哪個檔案、哪個欄位、預期什麼）。
- 若真的要忽略某種錯誤，註解寫明**為什麼**可以忽略。

---

## ✎ 修改既有檔案的守則

### 保留原風格

- **縮排**：此專案使用 Tab。
- **命名風格**：snake_case 為主，dataclass 欄位對齊空白有刻意排版，保留既有排版。
- **import 順序**：Standard library → Third-party → Local，區塊間空一行。

### 最小改動原則

- 修改時聚焦在需要動的行。
- 若發現可優化但與當前任務無關，**用文字回報給使用者**，由使用者決定是否處理。

### 重構前先確認

- 變數重新命名、函數簽章變更、檔案搬移等影響 API 的行為，必須事先提出並確認。
- Patch 聚焦在使用者提出的需求上。

---

## 🤖 給 AI 助手的協作原則

### 決策前先問

遇到以下情況，**先問再動手**：
- 有多個合理設計（例：放在哪一層、是否建立 helper）。
- 可能影響多個檔案或跨專案。
- 涉及既有行為的變更（例：KPI 過濾邏輯從「skip」改為「過濾」）。

### 動手時要節制

- 一次只處理核心變更，次要的後續再說。
- 解釋「為什麼要這樣改」放在回覆中，程式碼裡只留關鍵 why。

---

## ☑ Review Checklist（產出 patch 前自問）

- [ ] 這段程式碼是否真的需要存在？有沒有跳過階梯 1–4？（§核心哲學 3）
- [ ] literal 是否直接表達，沒有包成不必要的函數？
- [ ] 註解是否說明「為什麼」，而非重述程式碼？
- [ ] 捷徑處是否加了 `todo:` 標記與升級路徑？（§技術債標記）
- [ ] helper 是否被 ≥ 2 處使用？
- [ ] 改動後有沒有函數超過 80 行、模組超過 600 行？（§何時該拆）
- [ ] 改動是否都與任務直接相關？（紅線）
- [ ] 既有註解與風格是否保留？
- [ ] patch 是否聚焦在單一任務？
