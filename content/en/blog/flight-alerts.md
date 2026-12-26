---
title: Know when the fare drops
slug: flight-alerts
date: 2024-03-27
status: published
featured: true
featured_order: 5
description: To find my family cheap tickets to Okinawa, I wrote a price checker. It knew how to send email, and MailTrigger took care of the phone.
line: crimson
stops: [Script emails the low fare, Subject is Flight Alert, Phone gets the news]
legacy: realcase_flight
---
Last summer I was in charge of my family’s flights to Okinawa. The brief was simple: as cheap as possible.

## Once a day was too slow

I set up price alerts on a comparison site and found that they arrived once a day. Fares move all the time, and by the time an email came, the good ones were often gone.

So I wrote a small Python script that checked prices every hour and told me when they fell below my target.

## The checking was quick. The telling was slow.

Checking prices took no time to write. Getting the message to the chat app on my phone was another matter: tokens to request, message formats to follow, rate limits to respect. It took longer than the price checker itself.

All I wanted was to send myself one sentence.

## Sending an email is enough

Email is easy for a script, just a few lines. So mine sends an email to [MailTrigger](/), and one route does the rest: mail with the subject “Flight Alert” becomes a message on my phone.

The moment the fare dropped, my phone buzzed. I bought the tickets at the lowest price I had seen in weeks.

## Your script can do this too

Anything that sends email can connect this way: a finished backup, a sensor over its limit, a report that is ready. You write your own logic, and a route delivers the news.

The [quick start](/doc/QuickStart.html) walks you through your first route.
