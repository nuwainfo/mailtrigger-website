---
title: Alerts that find the right person
slug: internal-notifications
date: 2024-03-08
status: published
featured: true
featured_order: 1
description: Alerts from Sentry, Jenkins, Uptime and Monit pass through MailTrigger, which looks up who is responsible and messages them on Telegram.
line: teal
stops: [A tool sends an alert, Look up the owner, Tell that person]
legacy: mailtrigger_internal_sevices
---
[MailTrigger](/) is a mailbox that gets things done: mail arrives, and it runs actions by your rules. We were its first users. Every monitoring tool we run now sends mail through `smtp.mailtrigger.app`, and routes take it from there.

## Sentry: errors go to the project owner

Sentry records errors in our software. This route picks up error-level emails and makes three stops:

1. Call an internal system for a list of projects and their owners. This action is a webhook, which means calling another system by its web address.
2. Read the project name from the subject, find it in the list, and set the owner as the recipient.
3. Send the message to the owner’s Telegram.

The list looks like this:

```json
{
  "Project 1": ["owner1@example.com", "owner2@example.com"],
  "Project 2": ["owner3@example.com"]
}
```

## Jenkins: a failed build goes to whoever changed the code

Jenkins turns code into something that runs. Its failure email lists the people behind the latest changes. The route reads the names, finds their addresses and tells them directly. If two people made the changes, both hear about it.

## Uptime: one sentence picks out the urgent ones

Uptime sends reminders 21, 14, 7 and 1 days before a certificate expires. We wanted the last-day reminder and the expiry notice, so we described that to AI:

> If the subject indicates that the server certificate is expiring tomorrow or has already expired, match this rule.

Matching emails continue to the engineer responsible for that domain.

## Monit: 30 minutes down is when it counts

Monit sends one email when a service stops and one when it returns. We care about a service that stopped and stayed down, which means comparing the two.

MailTrigger’s background jobs fit this well. We uploaded a small program that runs every 30 minutes, goes through the day’s mail, finds services that have been down for more than 30 minutes, and tells the engineer and their manager.

## How it feels now

- The alerts people receive are about their own work, so they read them.
- Failed builds, errors and outages appear in the right person’s Telegram.
- When people move, there is one place to update.

The same approach works for customers. See [Customers hear back at once](/blog/customer-support/).
