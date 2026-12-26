---
title: Customers hear back at once
slug: customer-support
date: 2024-03-14
status: published
featured: true
featured_order: 3
description: One route does two things, replying to the customer right away and handing the original to the team. Add AI and the reply can answer the question itself.
line: violet
stops: [Customer writes in, Reply goes out, Support gets the original]
legacy: mailtrigger_external_support
---
A customer who writes to support wants to know one thing first: did you get it? We answer that with a single [MailTrigger](/) route, which also gets our team started.

## The rule: mail sent to support

Any email to `support@mailtrigger.app` sets off the route, which runs two actions.

## Action one: reply to the customer

Auto Respond needs a subject and a message. Soon after writing, the customer gets a confirmation that we have the email and will answer as soon as we can.

## Action two: hand the original to the team

Forward sends the customer’s email to our internal support system, where colleagues track it and follow up.

## Let AI answer the question

A standard confirmation already helps, and AI can go one step further. Put an AI action before the auto reply and give it one instruction:

> Please write a professional and friendly reply to the following customer email, including a polite closing.

AI reads the email and writes the reply, and the next stop sends it. The full setup is in the docs under [LLM Action + Auto Respond Action](/doc/Recipes.html#llm-action-auto-respond-action).
