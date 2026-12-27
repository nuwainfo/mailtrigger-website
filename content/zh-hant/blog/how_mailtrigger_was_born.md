---
title: "MailTrigger 是怎麼誕生的：為 Sentry 和 Jenkins 打造的 SMTP 路由，直達 Telegram"
slug: how-mailtrigger-was-born
legacy: how_mailtrigger_was_born
date: 2024-02-23
status: published
description: "MailTrigger 為了馴服警示雜訊而生：這台 SMTP 路由器會濾掉重新啟動的垃圾通知，把 Sentry、Jenkins 和 Monit 的警示送給負責人，並轉送到 Telegram。"
featured: true
featured_order: 2
line: orange
stops: ["Monit 寄出狀態", "判斷有沒有恢復", "真的停了才通知"]
---
我們公司使用許多不同的工具，像是 Sentry、Jenkins、Monit、Healthchecks 和 Uptime。只要能設定，它們每一個都會寄通知信給管理員或工程師。

[MailTrigger](https://app.mailtrigger.app) 出現之前的痛
==========================================================

在 [MailTrigger](https://app.mailtrigger.app) 出現之前，我們有個真正頭痛的問題，尤其是其中一項服務：**Monit**。

我們有許多應用程式，常常在短時間內重新啟動好幾次。大多數時候，這些重新啟動都沒有影響。但 Monit 在服務每次停止*以及*每次重新啟動時，都會寄出一封電子郵件。然後呢？這些信全都直接進到管理員的收件匣。

你可以想像那種混亂。大量的信不斷堆積，大部分都是雜訊。有時我們只是想知道有沒有哪個應用程式**重新啟動失敗**，但收件匣已經被淹沒，沒有人想一封一封讀完。所以有些重新啟動失敗就這樣完全被漏掉了。

這讓我們開始思考：
**如果能濾掉吵雜的重新啟動通知信，只在服務真的沒有恢復時才收到警示，那該有多好？**

而且，有問題的不只是 Monit。

**Sentry** 也有它自己糟糕的地方。它會為*所有*層級的紀錄寄出通知，包括資訊、警告、錯誤，應有盡有。而且每位團隊成員都會收到*所有*專案的警示，連不是自己負責的專案也不例外。
結果呢？收件匣塞滿了大多無關的 Sentry 信件，大家開始完全忽略它們。

<p align="center">
  <img src="images/1/sentry_mess.png" alt="混亂的 Sentry 通知" style="width: 50%; height: auto;" />
</p>

## 管理專案和通知是一團亂

我們也管理許多不同的專案，每個專案都有各自負責的工程師。我們使用：

- **Sentry** 追蹤紀錄，
- **Jenkins** 自動建置，
- **Healthchecks** 確認專案正在執行，以及
- **Uptime** 監控連線和 SSL 狀態。

原本，我們必須在每個平台上分別設定通知信箱。每當有工程師換專案或離開團隊，我們就得進到這四個平台，手動更新電子郵件設定。

真的非常麻煩。

<p align="center">
  <img src="images/1/pain.png" alt="管理通知的痛苦" style="width: 50%; height: auto;" />
</p>

此外，工程師常常**不看電子郵件**。為什麼？
因為他們的收件匣被大量無關的訊息淹沒，都是和他們無關、也不歸他們負責的事。重要的警示被埋在裡面，要花太多時間篩選，才能找到真正重要的內容。到最後，大家乾脆不看了。

我們心想：
**如果能把警示直接送到 Telegram 或 WhatsApp，不是更好嗎？**
但 Sentry 和 Jenkins 只能寄電子郵件……所以，還是不理想。

## [MailTrigger](https://app.mailtrigger.app) 的構想

就在那時，我們靈光一閃：
**如果有一台 SMTP 伺服器，能接收所有這些電子郵件，再依照一些規則決定怎麼處理，會怎麼樣？**

於是我們想像了這樣的情境：

- 當 Monit 寄出通知信時，SMTP 伺服器會檢查這是真的故障，還是只是正常的重新啟動。
- 只有故障警示會寄給管理員。其他的呢？直接忽略。
- 當 Sentry 寄出紀錄警示時，我們可以只送給負責該專案的人。
- 這台 SMTP 伺服器也可以查看收件人，把信件內容轉送到對應工程師的 **Telegram**。
- 更好的是，我們可以讓 **Sentry、Jenkins、Healthcheck 和 Uptime** 都指向這一個 SMTP 位址。這樣就能在同一個地方管理誰會收到通知。

每當團隊有異動，我們只要在一個地方更新設定，也就是 **[MailTrigger](https://app.mailtrigger.app)**，就完成了。簡單太多了！

## [MailTrigger](https://app.mailtrigger.app) 就這樣誕生了

我們越討論，越覺得這其實是個**非常有價值的構想**。它為我們解決了許多煩人的問題。

開始使用 [MailTrigger](https://app.mailtrigger.app) 之後，前面提到的那些問題呢？一個接一個消失了。我們真的鬆了一口氣。

然後我們開始想：
也許外面的其他團隊也面臨同樣的問題。
**也許……[MailTrigger](https://app.mailtrigger.app) 也能幫上他們。**

<p align="center">
  <img src="images/1/value_mailtrigger.png" alt="MailTrigger 的價值" style="width: 50%; height: auto;"/>
</p>

---

在[下一篇文章]({filename}/mailtrigger_internal_sevices.md)裡，我們會帶你看看，我們究竟如何把 [MailTrigger](https://app.mailtrigger.app) 和 **Sentry**、**Jenkins**、**Healthchecks**、**Monit** 等工具串接起來，清理吵雜的警示，自動把對的訊息送給對的人。

