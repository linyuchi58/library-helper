# 借書小幫手（library-helper）— 給 Claude 的專案說明

> 這份檔案是「交接文件」。任何新的對話／新的 Claude 帳號接手時，先讀完這份再動手。
> 每次改版都要同步更新這份檔案裡過時的內容，讓下一位接手的人不用看舊對話。

## 1. 專案是什麼
- Chrome 擴充功能（Manifest V3），輔助「全國閱讀推動與圖書管理系統」`https://read.k12ea.gov.tw` 的「流通管理 → 書籍借閱與歸還」頁面。
- 使用者：國小圖書館志工（常只用右側數字鍵盤＋條碼機）。維護者：「阿集電腦教室」（學校資訊組長），溝通用**繁體中文**，常用手機看回覆，回覆要精簡。
- 官網按鈕連結：https://sites.google.com/view/linyuchi/

## 2. 檔案結構
```
借書小幫手/            擴充功能本體（使用者載入這個資料夾）
  manifest.json        版本號在這裡（version）
  content.js           主要邏輯：鍵盤攔截、面板、黃底大字區、逾期／可借框
  page-helper.js       MAIN world：直接呼叫系統 AngularJS 的 enterCardNo()
  background.js        語音（chrome.tts）、雲端同步、開設定頁
  common.js            預設設定 DEFAULT_SETTINGS、名單欄位、雲端上傳下載
  options.html/.js     設定頁（匯入名冊、雲端、各項顯示／語音開關、阿集電腦教室按鈕）
  xlsx.full.min.js     SheetJS（Apache-2.0，授權檔 xlsx_LICENSE.txt）
GoogleAppsScript_Code.gs   雲端試算表端（選用，TOKEN 密語）
數字鍵盤操作卡.html         列印用
名冊範本.csv               給其他學校
docs/images/               README 截圖（全部是模擬頁面＋虛構資料）
tests/                     模擬頁面與自動測試（只用虛構資料）
CHANGELOG.md               每一版的變更
dist/library-helper.zip    給使用者下載的打包檔（tools/build.py 產生；README 的下載連結指向它）
tools/build.py             打包＋更新 README 版號
```

## 3. 真實系統的關鍵事實（2026-11-26 在真實頁面上查證）
- 頁面是 **AngularJS 1.8.3 + jQuery 3.6**。
- 讀者欄：`<input id="card_no" ng-model="card_no" ng-keyup="$event.keyCode == 13 && enterCardNo()" placeholder="請輸入讀者證號">`
- 書籍欄：`<input id="no_book" ng-model="no_book" ng-readonly="no_book_disabled" ng-keyup="$event.keyCode == 13 && enterBookNo()" placeholder="請輸入書籍登錄號">`
- **系統在 keyup 才處理 Enter**。所以小幫手攔下 keydown 時，keypress／keyup 也必須一起攔（content.js 的 `S.swallow` / `eatUp`），否則系統會用空欄位再送一次，出現「讀者證號為空」「書籍登錄號為空」。
- 書籍欄輸入學生 → 改送讀者欄：page-helper.js 直接 `scope.card_no = 值; scope.enterCardNo(); $apply`，比模擬按鍵可靠。
- 指令碼是 **6 碼 `AAAAAA`（回讀者欄）、`BBBBBB`（回書籍欄）**，小幫手 5、6 碼都認。
- 查讀者後系統會清空讀者欄；讀者資訊區塊是 `ng-show="user_info"`，沒讀者時整塊（含書單表格）隱藏，量到的位置全是 0。
- 訊息格式：借書「書名… SR值… 已借出」；還書「書名（超過 15 字截斷…）已歸還 排架號 N (逾期N天)」。
- 讀者證號可設為學號或**身分證字號**（本校用身分證字號，大寫）。

## 4. 已確定的使用者需求（不要改掉）
- 胸號＝年級＋班序＋2 碼座號（本校 4 碼，例 2313）；各校可設 4/5 碼、自訂 GCCSS、或用名冊胸號欄。也接受 5 碼班級座號。
- 讀者欄、書籍欄都能輸入胸號／學號／身分證；選班級後只輸入座號。
- 數字鍵盤：`.` `*`＝跳書籍欄（還書，唸「還書」）；`+`＝下一位（唸「下一位」）；`-`＝下課模式⇄回班級；`/`＝選班級（/ 203 Enter）；書籍欄空白 Enter＝回讀者欄（唸「借書」）；讀者欄空白 Enter＝不送出。
- 工作模式：連續借書（借滿→游標回讀者欄）／借還書（借滿→游標留書籍欄）。
- 黃底大字區：借書顯示「5甲王小明」或「5年甲班王小明」；**借滿後仍保留學生姓名**；讀者不符→紅底並擋掃書；還書→「【已歸還】書名」（【已歸還】藍紫色 #5a3fd0）；**「還書中」只在「游標在書籍欄」且「系統畫面上沒有讀者姓名」時顯示**；游標回讀者欄→先隱藏。
- 預約記錄下方：有逾期→紅框列書名；沒逾期→綠框「還可借 N 本」；**借滿→紅色「已借滿，不能再借」，閃爍可在設定關閉（blinkFull）**。
- 大小拉桿（設定頁「大小調整」，拖曳即存）：bigFontPct（預設 60，100＝塞滿）、bigHeightPct、boxFontPct、boxHeightPct、panelPct（面板用 CSS zoom）。
- 還書時唸「已歸還，書名」，連續快速還書直接打斷上一句。
- 所有大字顯示與語音都有獨立開關，**預設全部開啟**；讀者證號預設身分證字號。
- 下載：README 頂端連結 `https://github.com/linyuchi58/library-helper/raw/main/dist/library-helper.zip`。更新檢查：讀 GitHub main 上的 `借書小幫手/manifest.json` 版號（每 12 小時），設定頁與面板顯示「🆕 有新版」。
- 設定頁提醒：改設定後到借還書頁面按 F5。面板顯示版本號；面板最下方有「🔄 重新整理（＝F5）」按鈕（location.reload，不靠擴充 API）。
- 贊助功能：**暫緩**（需先問學校政風；不要用家人掛名）。LICENSE：**尚未決定**，不要自行加。

## 5. 版本與發布規則（每次改動都要做，全自動，不用等使用者要求）
版本號 `主.次.修`（manifest.json 的 version）：
- **修**（1.1.2→1.1.3）：修 bug、文字或外觀微調
- **次**（1.1.x→1.2.0）：新增功能或設定項目
- **主**（1.x→2.0.0）：大改版、名單格式或操作方式不相容

每次改版的步驟：
1. 改程式 → 用 `tests/` 的模擬頁面跑測試（見第 7 節）。
2. 改 `借書小幫手/manifest.json` 的 version，然後執行 `python tools/build.py`（重新打包 `dist/library-helper.zip`、更新 README 頂端「下載最新版（vX.Y.Z）」）。**zip 一定要跟著 commit**，使用者的下載按鈕與自動更新提示都靠它。
3. 在 `CHANGELOG.md` 最上面加一段（版本、日期、改了什麼、為什麼）；README「更新紀錄」同步一行。
4. 若規格或系統事實有變，更新本檔第 3、4 節。
5. commit 訊息：`vX.Y.Z：一句話摘要`，內文條列；結尾加 Co-Authored-By 行。
6. push 到 main 後，把這次的短 commit 編號補進 CHANGELOG 該版標題的〔〕裡，再 commit 一次（訊息「CHANGELOG：記錄 vX.Y.Z commit」）。
   （這個工作環境推送 git tag 會被擋下，所以用 commit 編號當回復點；使用者若想要 Tag／Release，可自己在 GitHub 網頁建立。）
7. 若這台電腦有連線（remote-devices），同步複製到使用者的資料夾：`G:\我的雲端硬碟\__可離線編輯\AI\Antigravity\借書輔助工具\`（擴充功能在其中的 `借書小幫手\`）。
8. 回覆使用者：新版號、改了什麼、提醒「覆蓋資料夾 → chrome://extensions 重新載入 → 借還書頁按 F5 → 面板顯示新版號」。

回復舊版：查 CHANGELOG 的 commit 編號 → `git checkout <編號> -- 借書小幫手/`，或 GitHub 網址 `/tree/<編號>` → Download ZIP。

## 6. 隱私規則（絕對遵守）
- 真實學生名冊（`學生名單.xlsx` 等）只存在使用者的 G: 資料夾，**永遠不要 commit、不要放進截圖或程式碼**。
- 文件、截圖、測試一律用 `tests/fake_roster.csv` 的虛構資料。
- 在真實系統上測試（內建瀏覽器，使用者自己登入）只能用假證號（如 `ZZTEST001`）做查詢，**絕不做借書／還書動作**；測完重新整理頁面清掉注入的測試程式。
- 不輸入任何帳號密碼。

## 7. 測試方法
- `tests/demo-mock.html`：模擬借還書頁（jQuery 版，虛構學生）。`tests/shoot.py`：用 Playwright 載入擴充功能、匯入 `fake_roster.csv`、跑借書／借滿／逾期／讀者不符／還書／選班級並截圖（產生 docs/images）。
- 執行：`pip install playwright && python -m playwright install chromium`，在 tests/ 內 `python shoot.py`。
- 模擬頁用 keydown 處理 Enter；真實系統用 keyup（AngularJS）。涉及按鍵攔截的改動，最好再到真實頁面用假證號驗證。

## 8. 已知事項／待辦
- 系統本身偶有統計錯誤（借閱中冊數 -1），非小幫手問題。
- v1.1.3 修正：頁面暫時沒有讀者欄後，黃底大字區不再恢復（需 F5）的問題。
- v1.2.0：面板加重新整理按鈕（小幫手斷線時變紅）。
- v1.3.0：已借滿閃爍開關、大小調整拉桿、大字預設 60%。
- v1.4.0：一鍵下載 zip、自動檢查更新。
- v1.4.1：多份小幫手同時安裝時，用 `document.documentElement.dataset.libHelper` 只讓第一份運作，第二份設 `libHelperDup` 讓面板顯示紅框提示（曾造成 NumLock 關閉時一個數字變兩個）。
- 想法（未做）：名單維護介面（單筆增刪改）、上架 Chrome 線上應用程式商店（可真正自動更新）。
