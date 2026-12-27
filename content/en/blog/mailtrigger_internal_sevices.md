---
title: "How MailTrigger Changed the Way We Handle Notifications Internally"
slug: internal-notifications
legacy: mailtrigger_internal_sevices
date: 2024-03-08
status: published
description: "MailTrigger transforms internal notifications: Sentry, Jenkins, Healthchecks, Uptime and Monit and deliver critical alerts on Telegram to improve efficiency."
featured: true
featured_order: 1
line: teal
stops: ["A tool sends an alert", "Look up the owner", "Tell that person"]
---
Ever since [MailTrigger](https://app.mailtrigger.app) was introduced, we've made major improvements to how we handle notifications across all our internal services.


You might want to start with [Part 1: How MailTrigger Was Born]({filename}/how_mailtrigger_was_born.md) to understand the problems we faced and why we built [MailTrigger](https://app.mailtrigger.app) in the first place.

Sentry Integration
=====================

We changed Sentry’s SMTP server to point to `smtp.mailtrigger.app`. Then, we created a route in [MailTrigger](https://app.mailtrigger.app) called **"Sentry Project Owner Telegram Notification."** This route works as follows:

1. If the email subject starts with `[Sentry]`, is sent to our internal DevOps address (`devops@mailtrigger.app`), and contains `level = error` in the body, the route gets triggered.

2. The route fetches project-to-owner mappings from our internal service API and attaches this data to the email. In [MailTrigger](https://app.mailtrigger.app), this is done using a **Webhook Action** — a powerful tool that allows you to call any external API, fetch the result, and then **automatically attach the API response as a JSON file** to the incoming email.

   So in our case, when an email comes in, the Webhook Action calls our internal service registry API, retrieves a list of project owners, and appends it as a structured JSON attachment. Here’s what that might look like:

    {
      "Project 1": ["owner1@example.com", "owner2@example.com"],
      "Project 2": ["owner3@example.com"]
    }

3. A WASM-based action extracts the project name from the subject line, retrieves the responsible owners from the attachment, and updates the recipients list accordingly.

    For example, if the subject is `[Sentry] Project 1 Error`, the recipients will be replaced with:

    ```json
    ["owner1@example.com", "owner2@example.com"]
    ```

4. Finally, a Telegram Action sends the error message directly to the corresponding owners’ Telegram accounts.

This ensures developers only receive error-level alerts for the projects they actually manage—nothing more.

## Jenkins Integration

When a Jenkins build fails, it sends a notification email with a format like this:

---
**Jenkins Build Failure Notification**

**Build failed for job:** `Project Build`
**Build number:** `401`

**Revision:** `2318`
**Changes:**

- **[tim]** Fixed bugs
  _Refs #451_

- **[jolin]** Added feature
  _Refs #451_

---

In this example, both Tim and Jolin contributed to the failed build, so they should be the ones notified.

We updated Jenkins to use `smtp.mailtrigger.app` and added a new route in [MailTrigger](https://app.mailtrigger.app) called **"Jenkins Build Failure Telegram Notification."** Here's how it works:

1. If the subject starts with `[Jenkins]`, the route is triggered.

2. It fetches a mapping of developer names to email addresses (e.g., `Tim → tim@mailtrigger.app`) from our API and adds it to the email as an attachment.

3. A WASM Action parses the email content to extract names like `[tim]`, `[jolin]`, finds their corresponding emails from the attachment, and replaces the recipients accordingly.

4. A Telegram Action then sends the failure message directly to Tim and Jolin via Telegram.

## Healthchecks Integration

We applied the same logic to Healthchecks:

1. If the email subject contains `Service UP` or `Service DOWN`, the route is triggered.

2. The route pulls a domain-to-developer mapping (e.g., `app.mailtrigger.app → tim@mailtrigger.app`) and attaches it to the email.

3. A WASM Action finds the matching developer by parsing the domain in the subject and sets the correct recipients.

4. The message is sent to the developer’s Telegram account via action.

## Uptime Integration (with LLM Rules!)

Uptime sends service status emails, such as when a service goes UP or DOWN.
This works similarly to the healthcheck notifications mentioned earlier.
We use the same logic to build routing rules (routes) for these service status alerts, following the same pattern as described in the healthcheck section.

Our Uptime monitoring service also sends two types of emails:

- Notifications for certificates about to expire (1, 7, 14, 21 days before)
- Notifications for certificates already expired

But we only want to receive alerts for:

- Certificates expiring tomorrow
- Certificates that already expired today

To solve this, we used [MailTrigger](https://app.mailtrigger.app)’s **LLM Rule**:

1. We defined a rule with this prompt:
   _"If the subject indicates that the server certificate is expiring tomorrow or has already expired, match this rule."_

2. If the rule matches, the route fetches the domain-to-developer mapping.

3. The WASM Action locates the responsible developer by domain and sets them as the recipient.

4. A Telegram Action sends the notification to the developer’s Telegram account.

<p align="center">
  <img src="images/2/internal_flow.png" alt="internal_flow" style="width: 50%; height: auto;" />
</p>

## Monit Integration with Background Tasks

Monit notifications are tricky.

Each time a service restarts, it sends **two emails**:

- One for when the service stops
- One for when it restarts

Normally these come in under a minute. But here’s the scenario we care about:

> We receive a service stop notification, and **no restart email arrives after 30 minutes**.

That’s a real issue. This logic is too complex for routing alone, so we used **[MailTrigger](https://app.mailtrigger.app)’s background task system**.

Here’s how we implemented it:

1. We wrote a WASM script that:
    - Scans the day’s emails
    - Checks if any service stop email didn’t have a matching restart after 30+ minutes
    - Sends an alert to the responsible developer and their manager via Telegram

2. We uploaded the WASM and a `.sqlite3` database file to [MailTrigger](https://app.mailtrigger.app)’s background job system. Each task can have its own local DB for tracking.

3. We set the task to run every **30 minutes**.

4. That’s it—we finally eliminated Monit alert spam while keeping the important failures visible.

<p align="center">
  <img src="images/2/monit_flow.png" alt="monit_flow" style="width: 50%; height: auto;" />
</p>

## What’s Changed Since [MailTrigger](https://app.mailtrigger.app)

Since adopting [MailTrigger](https://app.mailtrigger.app), we’ve experienced dramatic improvements:

1. **Inbox clarity.** Only critical emails are delivered—so we actually check them.
2. **Faster alerts.** Build failures, errors, and downtime now go directly to the right people on Telegram.
3. **Simplified admin.** When roles change, we update routing in [MailTrigger](https://app.mailtrigger.app)—no more touching every service individually.

---

Thanks to [MailTrigger](https://app.mailtrigger.app), our internal alerting is cleaner, faster, and more maintainable.

<p align="center">
  <img src="images/2/benefit.png" alt="benefit" style="width: 50%; height: auto;" />
</p>

But this is just the beginning.
**In the [Next Post]({filename}/mailtrigger_external_support.md), we’ll show how [MailTrigger](https://app.mailtrigger.app) is helping us level up our customer support and automation workflows.**

