# Terraform 資源計數器（從 `.tfstate` 讀取）

這個專案提供一個小型 Python 腳本，用來在整個目錄樹中搜尋 Terraform state 檔（`.tfstate`），並**統計其中的資源數量**。

## 會統計什麼

Terraform 的 state 檔（JSON）在頂層通常有一個 `resources` 陣列。此腳本會同時計算兩種「數量」：

- **資源區塊（blocks）**：`resources[]` 的項目數（每個資源位址在 state 中通常是一筆）
- **資源實例（instances）**：`resources[].instances[]` 的總數（當使用 `count` / `for_each` 產生多個實例時，這個數字通常更符合「實際資源數」）

並且會分別輸出：

- **受管資源（managed）**：`mode == "managed"`
- **資料資源（data）**：`mode == "data"`

## 環境需求

- Python 3（不需要安裝第三方套件）

## 使用方式

預設會從目前目錄開始，**遞迴**搜尋所有 `.tfstate` 檔並統計：

```bash
python3 count_terraform_resources.py
```

指定要搜尋的目錄：

```bash
python3 count_terraform_resources.py --path /path/to/states
```

調整平行處理的工作執行緒數（當 state 檔很多時可加速）：

```bash
python3 count_terraform_resources.py --path . --workers 8
```

## 範例輸出

```
.: 5 managed blocks, 4 managed instances; 2 data blocks, 2 data instances
temp: 5 managed blocks, 5 managed instances; 1 data blocks, 1 data instances
Total: 10 managed blocks, 9 managed instances; 3 data blocks, 3 data instances
```

## 補充說明

- 腳本會在 `--path` 指定的目錄下，遞迴尋找副檔名為 `.tfstate` 的檔案。
- 若遇到檔案無法讀取或不是合法 JSON，會**略過**該檔案（不會讓整個統計中斷）。

