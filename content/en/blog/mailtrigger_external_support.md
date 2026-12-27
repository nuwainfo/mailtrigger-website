---
title: "How MailTrigger Improved and Automated Our Customer Support — LLM & AI"
slug: customer-support
legacy: mailtrigger_external_support
date: 2024-03-14
status: published
description: "MailTrigger automates customer support: instant auto-replies, SMTP forwarding to internal systems, centralized routing, and AI-generated responses coming soon."
featured: true
featured_order: 3
line: violet
stops: ["Customer writes in", "Reply goes out", "Support gets the original"]
---
In our [previous post]({filename}/mailtrigger_internal_sevices.md), we shared how [MailTrigger](https://app.mailtrigger.app) helped us streamline notifications across our internal systems.

Today, let’s take a look at how we use [MailTrigger](https://app.mailtrigger.app) to **optimize and automate our own product’s customer support workflow**.

Auto-Responding to Customer Emails
==================================

When a customer emails `support@mailtrigger.app`, we want to **automatically reply** with a message acknowledging receipt and letting them know we’ll get back to them as soon as possible.

This feature is powered by [MailTrigger](https://app.mailtrigger.app)’s built-in **`Auto Respond` Action**.

We created a route in [MailTrigger](https://app.mailtrigger.app) named **“Auto Reply to Customers.”** This route is triggered **whenever the recipient is `support@mailtrigger.app`**. We then attached the `Auto Respond` Action and configured:

- A subject line for the reply
- The body content of the auto-response email

And that’s it — just a few simple settings and we had automated acknowledgements ready for all incoming customer emails.

<p align="center">
  <img src="images/3/autorespond.png" alt="autorespond" style="width: 50%; height: auto;" />
</p>

## Forwarding Customer Emails Internally

Of course, we also wanted to **keep a copy of customer emails inside our internal support system**. That’s where [MailTrigger](https://app.mailtrigger.app)’s **`Forward SMTP` Action** comes in.

In the same route mentioned above, we added another action — a **forwarding rule** that sends a copy of the customer’s message to `support@mailtrigger.internal`.

This Forward SMTP Action is configured with:

- The SMTP server used to send the forwarded email
- The forwarding recipient address: `support@mailtrigger.internal`

So now, every time a customer emails `support@mailtrigger.app`, [MailTrigger](https://app.mailtrigger.app):

- Automatically replies to the customer
- Forwards the original message to our internal team for processing and tracking

<p align="center">
  <img src="images/3/forwarding.png" alt="forwarding" style="width: 50%; height: auto;" />
</p>

## Future: Smarter Auto-Replies with AI (LLM)

This current setup already makes life easier — but we’re also thinking ahead.

In the future, you’ll be able to configure [MailTrigger](https://app.mailtrigger.app) to use an **AI (LLM) (Large Language Model)** to automatically **generate personalized replies** based on the subject and content of each customer’s email.

Imagine replying to customer inquiries with custom-tailored responses — instantly, and without any manual work.

We might just release this feature soon. Stay tuned!

<p align="center">
  <img src="images/3/ai_respond.png" alt="ai_respond" style="width: 50%; height: auto;" />
</p>

---

[MailTrigger](https://app.mailtrigger.app) started as a solution for internal chaos, but it’s quickly become a core part of how we manage **both operations and customer support**.
**One inbox. One set of rules. Infinite possibilities.**
