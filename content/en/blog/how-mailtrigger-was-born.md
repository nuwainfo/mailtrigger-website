---
title: "Woken only for real outages: how MailTrigger began"
slug: how-mailtrigger-was-born
date: 2024-02-23
status: published
featured: true
featured_order: 2
description: Our monitoring tools sent so much email that the important messages drowned. So we built a mailbox that reads first and acts second.
line: orange
stops: [Monit reports status, Check whether it came back, Tell the engineer]
legacy: how_mailtrigger_was_born
---
We look after our systems with several tools. Sentry records errors, Jenkins builds our code, Healthchecks and Uptime confirm that services are alive, and Monit restarts the ones that stop. They have one thing in common: when something happens, they send an email.

## Too much mail is the same as no mail

Monit was the hardest to live with. It sent one email when a service stopped and another when it came back. Most restarts took moments, yet the inbox filled up with these pairs. The one service that stayed down slipped past us.

Sentry sent every project and every log level to everyone. Most of what landed in an inbox belonged to someone else, so people gradually stopped reading.

## One person moves, four settings change

Each project has its own engineers. Whenever someone changed projects or left, we opened Sentry, Jenkins, Healthchecks and Uptime and edited the recipients one by one.

We also wanted alerts on Telegram, where people would see them right away. Sentry and Jenkins, as we had them, could send email.

## What if the mailbox read the mail first?

Every tool could already send email. So we sent it all to one place and let that place decide:

- For Monit, check whether the service came back, and speak up when it stayed down.
- For Sentry, look up who owns the project and tell that person.
- Deliver to the engineer’s Telegram, where it gets seen.
- When people move, update one place.

That was the start of MailTrigger: a mailbox that does something when mail arrives. Once we were using it, those problems went away one by one.

How we connected each tool is in [Alerts that find the right person](/blog/internal-notifications/).
