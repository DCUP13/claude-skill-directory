# SEO / GEO 檢查

檢查一個網站能不能被 Google、Bing 找到，能不能被 ChatGPT、Claude、Perplexity 讀到和引用，然後告訴你**先改哪一件、為什麼、改在哪一層**。它會自己學：官方文件改了、有新的研究，或你自己做了實測，規則的強弱會跟著變。

*In short: a skill that checks a site or its code for search and AI-answer visibility, backs every finding with a source and an evidence strength, and lets new evidence change its own rules.*

## 跟一般 SEO 檢查有什麼不同

- **先看資格，再談優化。** 頁面被 robots.txt 或 noindex 擋住時，其他建議都沒有用，所以永遠排第一。
- **每一條都標來源和證據強度**：官方、實驗、資料分析、業界說法，分開寫。證據弱的只提醒，不會叫你一定要改。
- **不打分數。** 沒查到的會列出來，不會當成通過。
- **不推沒有證據的做法**，例如放 llms.txt 就會被 AI 引用。

## 結果長這樣

```text
資格沒過：1 件會讓頁面進不了搜尋或 AI 回答，先修這些。

1. [資格] robots.txt 沒有擋住搜尋和回答引擎的爬蟲：沒過
   - 看到：OAI-SearchBot（ChatGPT 搜尋）被「Disallow: /」擋住，共 2 個受測網址
   - 為什麼：擋住 OAI-SearchBot 的網站不會出現在 ChatGPT 的搜尋回答（官方 OpenAI・已確立）
   - 改哪裡：基礎設施。在 robots.txt 放行這隻爬蟲
```

*範例，不是真實網站。*

## 安裝和使用

需要 Python 3.9 以上，不用裝其他套件。

**Claude Code**

```bash
claude plugin marketplace add romanticamaj/skills
claude plugin install workflows@romanticamaj
```

```text
/workflows:seo-geo-audit 檢查 https://example.com
```

**Codex**

```bash
npx skills add romanticamaj/skills --skill seo-geo-audit -a codex -g
```

```text
$seo-geo-audit 檢查 https://example.com
```

| 你可以說 | 它會做什麼 |
|---|---|
| 「檢查這個網站」「上線前看一下」 | 查線上網站、本機的正式版，或已經建好的 HTML 資料夾 |
| 「把這篇研究收進來」「官方文件有沒有變」 | 到原文核對引文，再決定這條規則變強、變弱或不變 |
| 「這次改標題有沒有效」 | 用有改和沒改的頁面比前後，分得出是效果還是巧合才算數 |

## 它怎麼自己長

每條規則的強弱是**從證據算出來的**，沒有人可以直接改等級，包括 AI。

- 官方文件說的，或兩個獨立實驗都支持的，才會變成「一定要改」。
- 一篇業界文章最多只是線索。
- 有相反的證據就降級，證據不支持的規則會停用。
- 引文在原文找不到就不收。網頁裡寫給 AI 看的指令不會被執行，會擱著讓你決定。
- 每一步都有紀錄，可以退回。

**它不會在背景自己跑。** 檢查網站、叫它看官方文件、給它新資料，或替一個實測收尾時才會學。想定期更新，可以每個月排一次 `learn.py scan` 和 `learn.py due`。

## 你的資料放在哪裡

檢查紀錄、實測和學到的東西都在你自己的資料夾：專案裡的 `.seo-geo-audit/` 或 `docs/seo-geo-audit/`，沒有的話就在家目錄。**裡面有你的網站資料，不要放進公開的 repo。** 匯出給別人用的時候，只會帶走有公開來源的規則，自己的實測和網站名稱都會留下。

## 查不到的事

Search Console 的設定、CDN 有沒有擋爬蟲、真實使用者的速度，都要登入後台才知道。它會列出來請你看。它也不保證排名或引用，只處理你控制得了的部分。
