---
title: 客戶來信，馬上有回音
slug: customer-support
date: 2024-03-14
status: published
featured: true
featured_order: 3
description: 一條路線同時做兩件事：立刻回覆客戶，並把原信交給客服團隊。加上 AI，回覆還能針對內容來寫。
line: violet
stops: [客戶來信, 自動回信, 客服收到原信]
legacy: mailtrigger_external_support
---
客戶寫信給客服時，最想先知道一件事：你們收到了嗎？我們用 [MailTrigger](/zh-hant/) 的一條路線回答這個問題，同時讓團隊開始處理。

## 規則：寄到客服信箱的信

只要收件人是 `support@mailtrigger.app`，路線就會啟動，接著執行兩個動作。

## 動作一：立刻回覆客戶

「自動回信」只需要填主旨和內容。客戶寄出信之後，很快就會收到確認，知道我們已經收到，並會盡快回覆。

## 動作二：把原信交給團隊

「轉寄」把客戶的原信送到內部客服系統，讓同事追蹤和處理。

## 讓 AI 針對內容回覆

固定的確認信已經很有幫助，AI 可以再往前一步。在自動回信前面加一站 AI 動作，給它一句指示：

> 請針對以下客戶來信，寫一封專業友善的回覆，並附上禮貌的結尾。

AI 讀完來信寫出草稿，下一站的自動回信直接拿來寄出。完整設定在文件的 [LLM Action + Auto Respond Action](/doc/Recipes.html#llm-action-auto-respond-action)。
