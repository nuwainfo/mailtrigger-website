---
title: 三個網域，一個收件匣
slug: multi-domain-email
date: 2025-05-30
status: published
featured: true
featured_order: 4
description: 新公司 Anyway Workz 有三個網域、十多位同事。每個人只用一個主要信箱，就能收發三個網域的信。
line: blue
stops: [三個網域的信, 集中到主要信箱, 用任一網域回信]
legacy: first_customer
---
Airy 創辦了 [Anyway Workz Pte. Ltd.](https://anywayworkz.com/)，團隊十多人，手上有三個網域。網域就是信箱 @ 後面的那一段，三個網域代表每位同事有三個地址。

他希望每個人只管一個信箱。

## 收信：三個地址，集中到一處

以同事 Joanne 為例。[MailTrigger](/zh-hant/) 把寄到三個網域的信都轉到她的主要信箱 `joanne@anywayworkz.com`。她只要登入一個地方，記一組密碼。

## 寄信：從同一個地方，用任一個地址

Joanne 在 Gmail 裡把寄信主機設成 `smtp.mailtrigger.app`，填入 MailTrigger 的帳號密碼。之後寫信時，就能選擇用哪個地址寄出：

- `joanne@anyway.cool`
- `joanne@anyway.tw`
- `joanne@anywayworkz.com`

設定步驟在文件的 [Gmail SMTP Setup Guide](/doc/SendMail.html#gmail-smtp-setup-guide)。

## 每封來信，都有一則笑話

Airy 也希望寄信來的人馬上得到回應。他加了一條自動回信的路線，由 AI 在每封回覆裡寫一則笑話，最後用一句「Anyway, that's cool!」收尾，很像這家公司的個性。

接下來他打算讓不同網域有不同的語氣：正式的網域用專業的回覆，`@anyway.cool` 繼續說笑話。

## 費用

Airy 評估過 Google Workspace，以三個網域、十位同事估算，每月超過 300 美元。改用 MailTrigger 之後，他降低了費用，也多了自動回信和通知其他平台的能力。
