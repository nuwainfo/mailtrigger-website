---
title: 讓警報直接找到負責人
slug: internal-notifications
date: 2024-03-08
status: published
featured: true
featured_order: 1
description: Sentry、Jenkins、Uptime、Monit 的通知都先經過 MailTrigger，查出負責人，再送到他的 Telegram。
line: teal
stops: [工具寄出警報, 查出負責人, 通知本人]
legacy: mailtrigger_internal_sevices
---
[MailTrigger](/zh-hant/) 是一個會做事的信箱：信寄進來，它依照規則執行動作。我們自己就是第一個使用者。所有監控工具的寄信主機都改成 `smtp.mailtrigger.app`，接下來的事交給路線處理。

## Sentry：錯誤只通知專案負責人

Sentry 記錄程式發生的錯誤。這條路線只處理錯誤等級的信，然後走三站：

1. 呼叫公司內部的系統，取得「專案和負責人」對照表。這個動作叫 Webhook，意思是透過網址呼叫另一個系統。
2. 從主旨讀出專案名稱，對照表格，把收件人換成負責人。
3. 送到負責人的 Telegram。

對照表長這樣：

```json
{
  "Project 1": ["owner1@example.com", "owner2@example.com"],
  "Project 2": ["owner3@example.com"]
}
```

## Jenkins：建置失敗，通知改程式的人

Jenkins 把程式碼組成可以執行的版本。建置失敗的信裡會列出這次修改的人，路線讀出名字、查到信箱，再直接通知他們。兩個人改的，就通知兩個人。

## Uptime：用一句話挑出急件

Uptime 會在憑證到期前 21、14、7、1 天各寄一封提醒。我們只想在最後一天和過期當天收到通知，所以用一句話請 AI 判斷：

> 如果主旨表示伺服器憑證明天到期，或已經過期，就符合這條規則。

符合的信才會繼續往下走，送給負責那個網域的工程師。

## Monit：停了 30 分鐘才算數

Monit 在服務停止和恢復時各寄一封信。我們在意的是「停了，而且一直沒恢復」，這需要對照前後兩封信。

MailTrigger 的背景排程正好適合：我們上傳一支小程式，每 30 分鐘檢查當天的信，找出停止超過 30 分鐘還沒恢復的服務，再通知工程師和主管。

## 現在的樣子

- 收到的通知都和自己有關，所以大家會看。
- 建置失敗、錯誤、停機，直接出現在負責人的 Telegram。
- 人員異動時，只改一個地方。

同樣的做法也能用在客戶服務，請看[客戶來信，馬上有回音](/zh-hant/blog/customer-support/)。
