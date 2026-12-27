---
title: "一趟日本旅行如何催生 MailTrigger：即時通知"
slug: flight-alerts
legacy: realcase_flight
date: 2024-03-27
status: published
description: "一趟日本旅行催生了 MailTrigger：用 SMTP 寄一封信當作觸發，省去處理 API 的麻煩，再自動轉送到 LINE、Slack、WhatsApp，即時收到機票降價通知。"
featured: false
line: crimson
stops: ["程式寄出低價", "主旨是 Flight Alert", "手機收到通知"]
---
去年夏天，我幫家人規劃一趟日本沖繩之旅。身為稱職的兒子／哥哥／叔叔，我負責找機票。而且不是*隨便*什麼機票，**我們要的是最便宜的**。

所以我做了大多數人會做的事：用 Skyscanner 之類的網站設定機票通知。一開始看起來一切都很好……直到我發現一件惱人的事：

> 這些價格通知**一天只寄一次**。

<p align="center">
  <img src="images/0/price_alert.png" alt="價格通知" style="width: 50%; height: auto;" />
</p>

拜託，機票價格隨時都在變。一天一封電子郵件？這根本不夠用。我需要即時通知，價格*一降*就要知道。

自己動手做（以及隨之而來的頭痛）
==================================================

身為有點宅的技術人，我決定自己寫一個價格追蹤工具。我寫了一支 Python 小程式，每小時檢查一次機票價格。一旦看到價格低於我的目標，它就會傳 LINE 通知給我。

至少，計畫是這樣。

然後我試著真的用他們的 API 傳一則 LINE 訊息……哇，這個坑可真深。我得處理驗證權杖、奇怪的訊息格式、標頭、次數限制……很快就變成比我預期更多的工作。

我只是想傳一則訊息。為什麼會這麼複雜？

<p align="center">
  <img src="images/0/developer.png" alt="開發者" style="width: 50%; height: auto;" />
</p>

## [MailTrigger](https://app.mailtrigger.app) 登場：電子郵件進，通知出

就在那時，我靈光一閃。如果我根本不需要處理 LINE 繁瑣的 API 呢？

於是，我打造了一個小服務，叫做 **[MailTrigger](https://app.mailtrigger.app)**。它的概念是這樣的：

- 我寄一封電子郵件到一個特別的地址（透過 SMTP）
- [MailTrigger](https://app.mailtrigger.app) 讀取這封電子郵件
- 根據我設定的規則，把訊息轉送到 LINE、Slack 或 WhatsApp 等其他平台

它就像一套以電子郵件觸發的系統，超級簡單。

所以我設定了一條規則：
如果我寄出一封主旨為「Flight Alert」的電子郵件，[MailTrigger](https://app.mailtrigger.app) 就會把它轉送到我的 LINE。

完成。

我的 Python 程式不需要再學 LINE 的 API。它只要寄出一封普通的電子郵件，其餘的都由 [MailTrigger](https://app.mailtrigger.app) 處理。

<p align="center">
  <img src="images/0/scheme.png" alt="運作方式" style="width: 50%; height: auto;" />
</p>

## 結果呢？便宜的機票，還有一個新工具

多虧這套設定，價格一降，我**立刻**就收到通知。我成功買到了那幾週看過的最低價。任務完成。

但更重要的是，這整件事讓我明白了一個道理：

> 很多時候，人們只是想從程式、工具或應用程式觸發一個動作，而不必處理複雜的 API。

於是，[MailTrigger](https://app.mailtrigger.app) 誕生了。

## 這為什麼重要

[MailTrigger](https://app.mailtrigger.app) 讓建立通知流程變得超級簡單。你不需要了解每一個通訊軟體的細節。只要你的程式能寄電子郵件，這樣就夠了。

即時通知。沒有 API 的煩惱。寄封信就好。

如果你曾經寫過程式，心裡想著：「要是發生這件事時，我能收到通知就好了」，現在你可以了。

你可以先閱讀[第一篇：MailTrigger 是怎麼誕生的]({filename}/how_mailtrigger_was_born.md)，了解我們當初遇到的問題，以及為什麼要打造 [MailTrigger](https://app.mailtrigger.app)。
