---
title: "MailTrigger 如何改善並自動化我們的客戶支援：LLM 與 AI"
slug: customer-support
legacy: mailtrigger_external_support
date: 2024-03-14
status: published
description: "MailTrigger 讓客戶支援自動化：即時自動回覆、SMTP 轉寄到內部系統、集中路由，AI 產生的回覆也即將推出。"
featured: true
featured_order: 3
line: violet
stops: ["客戶來信", "自動回信", "客服收到原信"]
---
在[上一篇文章]({filename}/mailtrigger_internal_sevices.md)裡，我們分享了 [MailTrigger](https://app.mailtrigger.app) 如何幫助我們簡化內部系統的通知。

今天，讓我們來看看如何用 [MailTrigger](https://app.mailtrigger.app) **最佳化並自動化我們自家產品的客戶支援流程**。

自動回覆客戶來信
==================================

當客戶寄信到 `support@mailtrigger.app` 時，我們希望**自動回覆**一則訊息，告訴客戶我們已經收到信，並會盡快回覆。

這項功能由 [MailTrigger](https://app.mailtrigger.app) 內建的 **`Auto Respond` Action** 提供。

我們在 [MailTrigger](https://app.mailtrigger.app) 建立了一條名為**「Auto Reply to Customers」**的路線。**只要收件人是 `support@mailtrigger.app`**，這條路線就會觸發。接著我們加上 `Auto Respond` Action，並設定：

- 回覆信的主旨
- 自動回覆信的內文

就這樣，只要幾個簡單的設定，所有客戶來信的自動確認回覆就準備好了。

<p align="center">
  <img src="images/3/autorespond.png" alt="自動回覆" style="width: 50%; height: auto;" />
</p>

## 把客戶來信轉寄到內部

當然，我們也希望**在內部支援系統保留一份客戶來信的副本**。這就是 [MailTrigger](https://app.mailtrigger.app) 的 **`Forward SMTP` Action** 派上用場的地方。

在上面提到的同一條路線裡，我們加入了另一個動作：一條**轉寄規則**，把客戶訊息的副本寄到 `support@mailtrigger.internal`。

這個 Forward SMTP Action 的設定包括：

- 用來寄出轉寄信的 SMTP 伺服器
- 轉寄的收件地址：`support@mailtrigger.internal`

所以現在，每當客戶寄信到 `support@mailtrigger.app`，[MailTrigger](https://app.mailtrigger.app) 就會：

- 自動回覆客戶
- 把原始訊息轉寄給內部團隊處理和追蹤

<p align="center">
  <img src="images/3/forwarding.png" alt="轉寄客戶來信" style="width: 50%; height: auto;" />
</p>

## 未來：用 AI（LLM）讓自動回覆更聰明

目前的設定已經讓工作輕鬆許多，但我們也在思考下一步。

未來，你將可以設定 [MailTrigger](https://app.mailtrigger.app) 使用 **AI（LLM，大型語言模型）**，根據每封客戶來信的主旨和內容，自動**產生個人化的回覆**。

想像一下，用量身打造的內容回覆客戶詢問，而且立即送出，完全不需要人工處理。

我們可能很快就會推出這項功能，敬請期待！

<p align="center">
  <img src="images/3/ai_respond.png" alt="AI 回覆" style="width: 50%; height: auto;" />
</p>

---

[MailTrigger](https://app.mailtrigger.app) 最初是為了解決內部混亂而生，但它很快就成為我們管理**營運和客戶支援**的核心。
**一個收件匣。一套規則。無限可能。**
