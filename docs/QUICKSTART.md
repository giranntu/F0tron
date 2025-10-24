# F0tron 快速開始指南

## 概述

F0tron 是一個機構級的AI驅動量化交易工作流系統，可以將盤前準備時間從1-2小時縮短到~10分鐘。

## 快速設定 (5分鐘)

### 第一步：安裝依賴

```bash
# 創建虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt
```

### 第二步：配置API密鑰

```bash
# 複製環境變量模板
cp .env.example .env

# 編輯.env文件，至少配置一個數據源
nano .env  # 或使用你喜歡的編輯器
```

**最小配置**（選擇其中一個）：
- **Polygon.io** (推薦) - 最佳盤前數據
- **Finnhub** - 良好的替代方案
- **Yahoo Finance** - 免費（無需API密鑰）

**可選但推薦**：
- **OpenAI API** - 用於AI分析和新聞摘要

### 第三步：運行分析

```bash
# 運行基礎分析（不需要AI）
python scripts/run_analysis.py --no-sheets

# 完整分析（包含AI）
python scripts/run_analysis.py
```

## 獲取API密鑰

### 1. Polygon.io (推薦)

1. 訪問 [polygon.io](https://polygon.io)
2. 註冊免費帳戶
3. 獲取API密鑰
4. 在`.env`中設置：`POLYGON_API_KEY=你的密鑰`

**優點**：
- 優秀的盤前數據
- 實時行情
- 新聞整合
- 免費層級足夠使用

### 2. OpenAI (AI分析)

1. 訪問 [platform.openai.com](https://platform.openai.com)
2. 創建帳戶並添加信用
3. 生成API密鑰
4. 在`.env`中設置：`OPENAI_API_KEY=你的密鑰`

**費用**：
- GPT-4 Turbo: ~$0.01-0.03 per stock
- GPT-3.5: ~$0.001-0.003 per stock
- 分析20支股票 ≈ $0.20-0.60 (GPT-4)

### 3. Google Sheets（可選）

如果你想自動導出到Google Sheets：

1. 創建Google Cloud項目
2. 啟用Google Sheets API
3. 創建服務帳戶
4. 下載credentials JSON
5. 與服務帳戶共享你的Google Sheet
6. 配置`.env`：
   ```
   GOOGLE_SHEETS_CREDENTIALS_FILE=config/google_credentials.json
   GOOGLE_SHEET_ID=你的sheet_id
   ```

## 使用示例

### 基礎使用

```bash
# 分析前20名漲幅股票
python scripts/run_analysis.py

# 分析前50名
python scripts/run_analysis.py --limit 50

# 不導出到Google Sheets
python scripts/run_analysis.py --no-sheets

# 啟用調試日誌
python scripts/run_analysis.py --debug
```

### 輸出格式

F0tron 生成多種輸出：

1. **控制台輸出**：實時進度和排名前10
2. **JSON文件**：`output/analysis_YYYYMMDD_HHMMSS.json`
3. **Google Sheets**：自動更新的電子表格
4. **日誌文件**：`logs/f0tron.log`

### 範例輸出

```
======================================================================
F0tron - AI-Powered Pre-Market Stock Analysis
======================================================================
Analyzing top 20 pre-market gainers...

======================================================================
ANALYSIS COMPLETE
======================================================================
Total analyzed: 20
Successful: 18
Failed: 2
Execution time: 45.2s

TOP 10 RANKED STOCKS:
----------------------------------------------------------------------
Rank   Ticker   Price      PM %       Score    Rec
----------------------------------------------------------------------
1      AAPL     $150.25    +5.20%     87.3     BUY
2      TSLA     $245.80    +8.50%     85.1     STRONG_BUY
3      NVDA     $520.30    +6.10%     82.7     BUY
...
```

## 自定義配置

### 調整篩選條件

編輯 `config/config.yaml`：

```yaml
filters:
  gainers:
    top_n: 20           # 分析數量
    min_change_percent: 5.0   # 最小漲幅

  price:
    min: 1.0            # 最低價格
    max: 500.0          # 最高價格

  volume:
    min_volume: 100000  # 最小成交量
    min_relative_volume: 1.5  # 最小相對成交量
```

### 調整排名權重

根據你的交易風格調整權重：

```yaml
ranking:
  weights:
    premarket_change: 0.20    # 盤前變動
    relative_volume: 0.15     # 相對成交量
    technical_score: 0.15     # 技術分析
    news_sentiment: 0.15      # 新聞情緒
    catalyst_quality: 0.15    # 催化劑質量
    social_sentiment: 0.05    # 社交媒體
    liquidity: 0.10           # 流動性
    risk_adjusted: 0.05       # 風險調整
```

**策略建議**：
- **動能交易**：增加 `premarket_change` 和 `relative_volume`
- **新聞交易**：增加 `news_sentiment` 和 `catalyst_quality`
- **技術交易**：增加 `technical_score`

## 常見問題

### Q: 我沒有任何API密鑰可以使用嗎？

A: 可以！Yahoo Finance 不需要API密鑰。系統會自動使用它作為備選。
   只是某些功能（如盤前掃描器）可能受限。

### Q: AI分析是必需的嗎？

A: 不是。你可以不配置OpenAI密鑰就運行系統。
   你仍然可以獲得技術分析、新聞和排名。

### Q: 成本是多少？

A: 取決於你的配置：
   - Polygon免費層級：免費
   - Yahoo Finance：免費
   - OpenAI GPT-4：每次分析~$0.20-0.60（20支股票）
   - OpenAI GPT-3.5：每次分析~$0.02-0.06（更便宜的選擇）

### Q: 我可以在盤前使用嗎？

A: 是的！這就是它設計的目的。最佳時間是：
   - 美東時間早上 4:00-9:30（盤前交易時段）

### Q: 支持哪些市場？

A: 目前：美國股票市場（NYSE、NASDAQ）
   未來計劃：加密貨幣、外匯、期權

### Q: 多久運行一次？

A: 推薦：
   - 盤前：一次（早上7-8點）
   - 開盤時：一次（9:00-9:25）
   - 或者按需要手動運行

### Q: 結果保存在哪裡？

A: 多個位置：
   - JSON: `output/analysis_YYYYMMDD_HHMMSS.json`
   - Google Sheets: 你配置的sheet（實時更新）
   - 日誌: `logs/f0tron.log`

## 故障排除

### 錯誤："No API key configured"

**解決方案**：
1. 檢查`.env`文件是否存在
2. 確保至少配置了一個數據提供商的API密鑰
3. 檢查環境變量是否正確加載

### 錯誤："No gainers found"

**可能原因**：
1. 市場休市
2. 篩選條件太嚴格
3. API限制

**解決方案**：
- 調整篩選條件（降低最小價格/成交量）
- 檢查API配額
- 使用 `--debug` 查看詳細信息

### 錯誤："Rate limit exceeded"

**解決方案**：
1. 等待幾分鐘後重試
2. 減少分析的股票數量
3. 升級API計劃
4. 啟用緩存（默認啟用）

## 下一步

1. ✅ 完成基本設置
2. ✅ 運行第一次分析
3. 📊 設置Google Sheets（可選）
4. 🤖 添加AI分析（推薦）
5. ⚙️ 自定義配置以匹配你的交易風格
6. 📈 回測並調整權重
7. 🔄 將其加入你的日常工作流程

## 進階功能

一旦你熟悉基礎功能，探索：

- **自定義技術指標** - 添加你自己的指標
- **機器學習排名** - 使用歷史數據訓練模型
- **實時警報** - 設置通知
- **回測** - 測試策略效果
- **多時間框架分析** - 日內 + 波段交易

## 需要幫助？

- 📖 查看完整文檔：`ARCHITECTURE.md`
- 🐛 報告問題：GitHub Issues
- 💬 討論：GitHub Discussions
- 📧 聯繫：項目維護者

---

**祝交易順利！** 🚀

記住：F0tron是一個工具，不是建議。始終做好自己的研究。
