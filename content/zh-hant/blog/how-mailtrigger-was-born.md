---
title: 服務真的停了才叫你：MailTrigger 的起點
slug: how-mailtrigger-was-born
date: 2024-02-23
status: published
featured: true
featured_order: 2
description: 監控工具寄來的信太多，真正重要的反而被淹沒。我們因此做了一個會先看信再行動的信箱。
line: orange
stops: [Monit 寄出狀態, 判斷有沒有恢復, 真的停了才通知]
legacy: how_mailtrigger_was_born
---
我們公司同時用好幾套工具照顧系統：Sentry 記錄程式錯誤，Jenkins 自動建置程式，Healthchecks 和 Uptime 確認服務還活著，Monit 負責重新啟動停掉的服務。它們有一個共同點：有事就寄信。

## 信太多，等於沒有信

Monit 最讓人頭痛。服務停止寄一封，重新啟動再寄一封。大多數重啟只要幾秒就恢復，信箱卻塞滿了這些來回通知。真正停下來沒有恢復的那一次，就這樣被漏掉。

Sentry 則是把所有專案、所有等級的紀錄寄給每一個人。收件匣裡大半是別人的專案，大家漸漸就不看了。

## 換一個人，要改四個地方

每個專案有自己的負責工程師。只要有人換專案或離職，我們就得打開 Sentry、Jenkins、Healthchecks、Uptime，一個一個改收件人。

我們也想把警報直接送到 Telegram，讓人馬上看到。可是 Sentry 和 Jenkins 當時的通知方式就是寄信。

## 如果信箱會先看信呢？

既然每套工具都會寄信，那就讓它們全部寄到同一個地方，由這個地方來判斷：

- Monit 的信，先看服務有沒有恢復，真的停了才通知。
- Sentry 的信，先查專案是誰負責，再送給那個人。
- 通知送到工程師的 Telegram，讓他馬上看到。
- 人員異動時，只改這一個地方。

這就是 MailTrigger 的起點：一個收到信之後會做事的信箱。上線之後，前面那些麻煩一個接一個消失了。

我們怎麼把每套工具接上來，寫在[讓警報直接找到負責人](/zh-hant/blog/internal-notifications/)。
