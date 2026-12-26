.. _integrations:

Integrations
============

Welcome to the **MailTrigger Integrations** section! This is where MailTrigger comes alive — sending emails, pinging your **Telegram** group, dropping alerts in **Slack**, or even replying to users automatically.

.. note::

   Each **Action** is what MailTrigger *does* when your rule matches an email. Use them to build powerful automations.
   To better understand how actions work, see the :ref:`key-concept-action` section.

For each action, you’ll learn:

- **What it does**
- **How to configure it** (parameters)

.. contents:: **Available Actions**
   :depth: 2
   :local:

Chat & Messaging Notifications
------------------------------

.. _telegram-action:

Telegram Action
^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/telegram.webp" width="40" alt="Telegram icon">
        <span style="font-size: 16px;">Send real-time messages via Telegram Bot.</span>
    </div>

**Parameters**:

- ``botToken`` – Bot token from BotFather
- ``chatId`` – Chat or group ID
- ``body`` – Message (default: email body)
- ``title`` – Title (default: email subject)

.. note::

   To obtain ``botToken`` and ``chatId``, see:
   `Telegram integration guide <https://github.com/caronc/apprise/wiki/notify_telegram>`_ and
   `Chat ID instructions <https://www.alphr.com/find-chat-id-telegram/>`_

Discord Action
^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/discord.png" width="40" alt="icon">
        <span style="font-size: 16px;">Send rich notifications to Discord via webhook.</span>
    </div>

**Parameters**:

- ``webhookId`` – Discord webhook ID
- ``webhookToken`` – Discord webhook token
- ``botname`` *(optional)* – Bot display name
- ``body`` – Content
- ``title`` – Title

.. note::

   To obtain ``webhookId`` and ``webhookToken``, see:
   `Discord integration guide <https://github.com/caronc/apprise/wiki/Notify_discord>`_

Slack Action
^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/slack.png" width="40" alt="icon">
        <span style="font-size: 16px;">Post messages to a Slack channel via webhook or OAuth.</span>
    </div>

**Parameters**:

- ``webhookUrl`` *(optional)* – Incoming Webhook URL
- ``oAuthToken`` *(optional)* – Slack bot token
- ``channels`` – Target channels (e.g., ``#alerts``)
- ``body`` – Message
- ``title`` – Subject

.. note::

   To obtain ``webhookUrl``, ``oAuthToken``, and ``channels``, see:
   `Slack integration guide <https://github.com/caronc/apprise/wiki/Notify_slack>`_

LINE Action
^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/line.png" width="40" alt="icon">
        <span style="font-size: 16px;">Push messages to LINE users using your official LINE channel.</span>
    </div>

**Parameters**:

- ``token`` – Channel access token
- ``userId`` – LINE user ID(s)
- ``body`` – Message
- ``title`` – Subject

.. note::

   To obtain ``token`` and ``userId``, see:
   `LINE integration guide <https://github.com/caronc/apprise/wiki/Notify_line>`_

Microsoft Teams Action
^^^^^^^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/msteams.png" width="40" alt="icon">
        <span style="font-size: 16px;">Send notifications directly to Microsoft Teams via webhook.</span>
    </div>

**Parameters**:

- ``webhookUrl`` – Full Teams webhook URL
- ``body`` – Message
- ``title`` – Subject

.. note::

   To obtain ``webhookUrl``, see:
   `Microsoft Teams guide <https://github.com/caronc/apprise/wiki/Notify_workflows>`_

WhatsApp Action
^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/whatsapp.webp" width="40" alt="icon">
        <span style="font-size: 16px;">Send WhatsApp messages using Meta’s WhatsApp Cloud API.</span>
    </div>

**Parameters**:

- ``token`` – Meta access token
- ``from`` – From Phone ID (not a number)
- ``target`` – Target WhatsApp user
- ``template`` – WhatsApp template name
- ``body`` – Message
- ``title`` – Subject

.. note::

   To obtain ``token``, ``from``, ``target``, and ``template``, see:
   `WhatsApp integration guide <https://github.com/caronc/apprise/wiki/Notify_whatsapp>`_


Core Email Actions
------------------

SMTP Action
^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/smtp.png" width="40" alt="icon">
        <span style="font-size: 16px;">Send emails using an external SMTP provider.</span>
    </div>

**Parameters**:

- ``smtp_server`` – SMTP host (e.g., ``smtp.gmail.com``)
- ``smtp_port`` – Port (commonly 587 or 465)
- ``smtp_tls`` – Use TLS (true/false)
- ``smtp_username`` – SMTP login
- ``smtp_password`` – SMTP password or app-specific password
- ``smtp_email`` *(optional)* – Sender email if different from login
- ``subject`` *(optional)* – Override email subject
- ``body`` *(optional)* – Override email body
- ``recipients`` *(optional)* – Override recipients; if empty, use the original recipients from the email

Forward Action
^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/forward.png" width="40" alt="icon">
        <span style="font-size: 16px;">Repackages and forwards the email to another recipient.</span>
    </div>

.. note::

   **SPF**: Add ``a:smtp.mailtrigger.app`` to your domain’s SPF record.

   **DKIM**: Add the DKIM public key (provided in MailTrigger) to your domain’s DNS
   to allow receiving servers to verify your messages.

**Parameters**:

- ``receivers`` – Comma-separated recipient addresses
- ``body`` *(optional)* – Override email body
- ``title`` *(optional)* – Override email subject
- ``timeout`` – Connection timeout (default: 30s)


Auto Respond Action
^^^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/autorespond.png" width="40" alt="icon">
        <span style="font-size: 16px;">Automatically replies to the sender of a received email.</span>
    </div>

**Parameters**:

- ``subject`` – Subject of reply
- ``body`` – Content of reply
- ``smtp_server`` – SMTP host
- ``smtp_port`` – SMTP port
- ``smtp_tls`` – Use TLS
- ``smtp_username`` – SMTP login
- ``smtp_password`` – SMTP password

MailTrigger SMTP Action
^^^^^^^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/relay.png" width="40" alt="icon">
        <span style="font-size: 16px;">Send email using MailTrigger’s built-in SMTP.</span>
    </div>

.. note::

   **SPF**: Add ``a:smtp.mailtrigger.app`` to your domain’s SPF record.

   **DKIM**: Add the DKIM public key (provided in MailTrigger) to your domain’s DNS
   to allow receiving servers to verify your messages.


**Parameters**:

- ``timeout`` – SMTP connection timeout (default: 30s)


API Integration
---------------

Webhook (API) Action
^^^^^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/webhook.png" width="40" alt="icon">
        <span style="font-size: 16px;">Trigger an external API with mail data as payload.</span>
    </div>

**Parameters**:

- ``method`` – HTTP verb (GET, POST, etc.)
- ``webhook_url`` – Target endpoint
- ``headers`` – JSON of headers
- ``data`` – JSON payload
- ``params`` – URL parameters
- ``timeout`` – Timeout in seconds (default: 10)

Automation & Intelligence
-------------------------

LLM Action
^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/llm.png" width="40" alt="icon">
        <span style="font-size: 16px;">Send the email to a large language model (LLM) for smart decisions.</span>
    </div>

**Parameters**:

- ``prompt`` – Prompt text for the model
- ``max_retry`` – Retry attempts (default: 10)
- ``temperature`` – Creativity (default: 1.0)

Javascript Action
^^^^^^^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/js.png" width="40" alt="icon">
        <span style="font-size: 16px;">Run JavaScript to analyze or transform mail content.</span>
    </div>

**Parameters**:

- ``jsCode`` – JavaScript returning dict like ``{ attach: true/false, ... }``

Custom WASM Action
^^^^^^^^^^^

.. raw:: html

    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 10px;">
        <img src="integrations/wasm.png" width="40" alt="icon">
        <span style="font-size: 16px;">Run a WebAssembly binary to fully customize mail behavior.</span>
    </div>

**Parameters**:

- ``wasm_parameter`` – JSON object passed to WASM runtime

----

Want to add your own action? Reach out to us or check our developer guide!
