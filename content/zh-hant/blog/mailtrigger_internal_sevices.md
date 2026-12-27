---
title: "MailTrigger 如何改變我們處理內部通知的方式"
slug: internal-notifications
legacy: mailtrigger_internal_sevices
date: 2024-03-08
status: published
description: "MailTrigger 改變了內部通知：整合 Sentry、Jenkins、Healthchecks、Uptime 和 Monit，把重要警示送到 Telegram，提升效率。"
featured: true
featured_order: 1
line: teal
stops: ["工具寄出警報", "查出負責人", "通知本人"]
---
自從導入 [MailTrigger](https://app.mailtrigger.app) 以來，我們處理所有內部服務通知的方式有了重大改善。


你可以先閱讀[第一篇：MailTrigger 是怎麼誕生的]({filename}/how_mailtrigger_was_born.md)，了解我們當初遇到的問題，以及為什麼要打造 [MailTrigger](https://app.mailtrigger.app)。

Sentry 整合
=====================

我們把 Sentry 的 SMTP 伺服器改成指向 `smtp.mailtrigger.app`，然後在 [MailTrigger](https://app.mailtrigger.app) 建立一條名為**「Sentry Project Owner Telegram Notification」**的路線。這條路線的運作方式如下：

1. 如果電子郵件主旨以 `[Sentry]` 開頭、寄到我們的內部 DevOps 地址（`devops@mailtrigger.app`），而且內文包含 `level = error`，就會觸發這條路線。

2. 這條路線會從我們的內部服務 API 取得專案與負責人的對照表，並把資料附加到電子郵件上。在 [MailTrigger](https://app.mailtrigger.app) 裡，這是透過 **Webhook Action** 完成的。這是一項強大的工具，讓你呼叫任何外部 API、取得結果，再**自動把 API 回應以 JSON 檔案附加**到收到的電子郵件。

   所以在我們的例子裡，當電子郵件進來時，Webhook Action 會呼叫我們的內部服務登錄 API，取得專案負責人清單，並以結構化的 JSON 附件加到信上。內容大概像這樣：

    {
      "Project 1": ["owner1@example.com", "owner2@example.com"],
      "Project 2": ["owner3@example.com"]
    }

3. 一個以 WASM 撰寫的動作會從主旨取出專案名稱，從附件找到負責人，再據此更新收件人清單。

    例如，如果主旨是 `[Sentry] Project 1 Error`，收件人就會被替換成：

    ```json
    ["owner1@example.com", "owner2@example.com"]
    ```

4. 最後，Telegram Action 會把錯誤訊息直接傳到對應負責人的 Telegram 帳號。

這樣可以確保開發人員只收到自己實際負責的專案的錯誤層級警示，不會有其他的。

## Jenkins 整合

當 Jenkins 建置失敗時，會寄出格式如下的通知信：

---
**Jenkins Build Failure Notification**

**Build failed for job:** `Project Build`
**Build number:** `401`

**Revision:** `2318`
**Changes:**

- **[tim]** Fixed bugs
  _Refs #451_

- **[jolin]** Added feature
  _Refs #451_

---

在這個例子裡，Tim 和 Jolin 都參與了這次失敗的建置，所以應該通知他們兩位。

我們把 Jenkins 改成使用 `smtp.mailtrigger.app`，並在 [MailTrigger](https://app.mailtrigger.app) 新增一條名為**「Jenkins Build Failure Telegram Notification」**的路線。它的運作方式如下：

1. 如果主旨以 `[Jenkins]` 開頭，就會觸發這條路線。

2. 它會從我們的 API 取得開發人員名稱與電子郵件地址的對照表（例如 `Tim → tim@mailtrigger.app`），並以附件加到電子郵件上。

3. WASM Action 會解析電子郵件內容，取出 `[tim]`、`[jolin]` 這類名稱，從附件找到對應的電子郵件地址，再據此替換收件人。

4. 接著，Telegram Action 會透過 Telegram 把失敗訊息直接傳給 Tim 和 Jolin。

## Healthchecks 整合

我們對 Healthchecks 套用同樣的邏輯：

1. 如果電子郵件主旨包含 `Service UP` 或 `Service DOWN`，就會觸發這條路線。

2. 這條路線會取得網域與開發人員的對照表（例如 `app.mailtrigger.app → tim@mailtrigger.app`），並附加到電子郵件上。

3. WASM Action 會解析主旨中的網域，找到對應的開發人員，並設定正確的收件人。

4. 訊息會透過動作傳到該開發人員的 Telegram 帳號。

## Uptime 整合（搭配 LLM 規則！）

Uptime 會寄出服務狀態信，例如服務上線或離線。
這和前面提到的 Healthchecks 通知運作方式類似。
我們依照 Healthchecks 一節所說明的模式，用同樣的邏輯為這些服務狀態警示建立路由規則（路線）。

我們的 Uptime 監控服務還會寄出兩種電子郵件：

- 憑證即將到期的通知（到期前 1、7、14、21 天）
- 憑證已經到期的通知

但我們只想收到以下警示：

- 明天到期的憑證
- 今天已經到期的憑證

為了解決這個問題，我們使用了 [MailTrigger](https://app.mailtrigger.app) 的 **LLM Rule**：

1. 我們用這段提示詞定義了一條規則：
   _「如果主旨指出伺服器憑證明天到期或已經到期，就符合這條規則。」_

2. 如果符合規則，路線會取得網域與開發人員的對照表。

3. WASM Action 會依網域找到負責的開發人員，並設為收件人。

4. Telegram Action 會把通知傳到該開發人員的 Telegram 帳號。

<p align="center">
  <img src="images/2/internal_flow.png" alt="內部通知流程" style="width: 50%; height: auto;" />
</p>

## 用背景任務整合 Monit

Monit 的通知比較棘手。

每次服務重新啟動時，它都會寄出**兩封電子郵件**：

- 一封在服務停止時寄出
- 一封在服務重新啟動時寄出

通常這兩封信會在一分鐘內送達。但我們在意的是這種情況：

> 我們收到服務停止的通知，但**過了 30 分鐘仍沒有收到重新啟動的信**。

這才是真正的問題。這段邏輯對單純的路由來說太複雜，所以我們使用了 **[MailTrigger](https://app.mailtrigger.app) 的背景任務系統**。

我們的實作方式如下：

1. 我們寫了一支 WASM 程式，它會：
    - 掃描當天的電子郵件
    - 檢查有沒有任何服務停止信，在 30 分鐘以上仍沒有對應的重新啟動信
    - 透過 Telegram 傳送警示給負責的開發人員和他們的主管

2. 我們把 WASM 和一個 `.sqlite3` 資料庫檔案上傳到 [MailTrigger](https://app.mailtrigger.app) 的背景工作系統。每項任務都可以有自己的本機資料庫，用來追蹤狀態。

3. 我們把任務設定為每 **30 分鐘**執行一次。

4. 就這樣，我們終於消除了 Monit 的大量警示，同時讓重要的故障保持可見。

<p align="center">
  <img src="images/2/monit_flow.png" alt="Monit 處理流程" style="width: 50%; height: auto;" />
</p>

## 使用 [MailTrigger](https://app.mailtrigger.app) 之後的改變

採用 [MailTrigger](https://app.mailtrigger.app) 以來，我們感受到巨大的改善：

1. **收件匣變清爽。**只有重要的電子郵件會送達，所以我們真的會看。
2. **警示更快。**建置失敗、錯誤和停機，現在都會透過 Telegram 直接送到對的人手上。
3. **管理更簡單。**當職務異動時，我們在 [MailTrigger](https://app.mailtrigger.app) 更新路由，不必再逐一調整每項服務。

---

多虧了 [MailTrigger](https://app.mailtrigger.app)，我們的內部警示更清楚、更快，也更容易維護。

<p align="center">
  <img src="images/2/benefit.png" alt="帶來的好處" style="width: 50%; height: auto;" />
</p>

但這只是開始。
**在[下一篇文章]({filename}/mailtrigger_external_support.md)裡，我們會介紹 [MailTrigger](https://app.mailtrigger.app) 如何幫助我們提升客戶支援和自動化流程。**

