Tutorial
========

Let’s learn by example.

In this tutorial, you’ll build a smart email routing workflow using **MailTrigger**.

It’s based on a real-world scenario:

- GitHub automatically emails issue notifications to **support@example.com**
- You want to forward **only payment-related issues** to the **Finance team**

You’ll learn how to:

- Set up a **rule** that detects “payment” in the subject
- Forward matching emails to **alice@example.com**
- Optionally, send a **Telegram alert** for faster visibility

By the end, you’ll have a working MailTrigger route that turns incoming GitHub issue emails into **automated multi-channel alerts** — without modifying your existing GitHub workflow.

The Story
---------

Your company’s GitHub repository has a workflow that e-mails every newly opened
Issue to **support@example.com**. That works well—until an Issue involves a
customer payment. Finance also needs those payment-related messages, otherwise
they may miss urgent billing tasks.

Rather than maintaining two separate workflows (or flooding Finance with every
Issue), you decide to use **MailTrigger** to:

* keep sending **all** Issue notifications to Support, and
* automatically forward **only** the “payment” ones to
  **alice@example.com** in the Finance team.

Goal & Expected Outcome
-----------------------

After completing this tutorial you will be able to:

* Detect **GitHub Issues** whose e-mail subject includes the word *payment*.
* Forward those specific messages to **alice@example.com** while still
  delivering the original to **support@example.com**.
* as an **enhancement**, also receive those messages via **Telegram**.

In short, MailTrigger will route two copies of the same e-mail to different
recipients based on its content.

.. note::

  In MailTrigger, a **Rule** decides *when* something should happen, an **Action** defines *what* to do, and a **Route** connects them together into a workflow.

  For a deeper understanding of these terms, see the :ref:`Key Concepts <key-concepts>` section.

Step-by-Step Guide
------------------

1. Create Your Account and Mailbox
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Go to `MailTrigger <https://app.mailtrigger.app/>`_ and click **Sign Up**.
2. After verifying your email, log in to the dashboard.
3. Navigate to **Domains → Add Domain** and provide:

   * **Domain** – e.g. ``example.com``

   .. image:: images/quickstart/domain/create_domain.png
      :width: 600px
      :align: center
      :alt: Create Domain

4. Add the provided **TXT** verification record to your domain's DNS settings.

  .. image:: images/quickstart/domain/domain_dns.png
      :width: 600px
      :align: center
      :alt: Domain DNS

5. Click the **Verify Domain** button. A green **Verified** badge confirms success.

  .. image:: images/quickstart/domain/domain_verify_ok.png
      :width: 600px
      :align: center
      :alt: domain_verify_ok

  .. note::

   DNS changes can take time to propagate. If verification fails right after you click "Verify Domain", please wait a bit and try again. You can return to this page anytime from the domain list by clicking the "Verify domain" button on the right side of your domain.

   .. image:: images/quickstart/domain/verify_domain_button.png
      :width: 600px
      :align: center
      :alt: verify_domain_button

6. Go to **Mailboxes → Add Mailbox**, choose the verified domain, set a user name (e.g. ``devops``),
   and assign a password.

   .. image:: images/tutorial/mailbox/create_mailbox.png
      :width: 600px
      :align: center
      :alt: Mailbox creation

   .. note::

      This mailbox (e.g. ``devops@example.com``) will be used to authenticate when sending emails via MailTrigger’s SMTP server.

7. Once done, keep your email address and password handy — you’ll use them in your GitHub workflow next.


2. Create the Payment Keyword Rule
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Target**: *Subject*
* **Rule Type**: *Includes Text*
* **Value**: ``payment``

This rule matches any e-mail whose subject includes the word *payment*
(case-insensitive).

  .. image:: images/tutorial/forward/rule.png
        :width: 600px
        :align: center
        :alt: Rule creation

.. note::

   ✅ **Testing Rules**

   After creating a Rule, click the **Test** button on the right of the Rule entry.
   You can enter a test email manually, and run the test to verify whether the Rule
   matches the test input. The result will clearly indicate if the Rule worked as expected.

3. Create the Forward Action
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Name**: ``Forward to Alice``
* **Action Type**: *Forward (SMTP)*
* **Parameters**

  * ``receivers``: ``alice@example.com``


.. image:: images/tutorial/forward/action.png
      :width: 600px
      :align: center
      :alt: Rule creation

|

.. image:: images/tutorial/forward/action_params.png
      :width: 600px
      :align: center
      :alt: Rule creation

.. note::

   ✅ **Testing Actions**

   After creating an Action, click the **Test** button next to the Action.
   You can input a test email message and run the test.
   The result will show whether the Action executed successfully and display detailed logs.

   ⚠️ Action tests **do send real messages**, so make sure the configuration is correct
   and your receivers are ready to receive them.

4. Create the Route
~~~~~~~~~~~~~~~~~~~

* **Name**: ``Payment-Issue → Alice``
* **Mailbox**: ``devops@example.com``
* **Rules to Apply**

  1. **Sender =** ``devops@example.com``   *(auto-generated when the mailbox was created)*
  2. **Subject contains "payment"**        *(the rule from Step 2)*

* **Mail Filter Option** : **Match All Rules**

  .. note::

     ``Match All Rules`` means *both* conditions must be true
     before the route can run.

* **Actions**: ``Forward to Alice``

* **Execution Mechanism**: *Sequential* (only one action, so order is irrelevant)

* **Pass to Next Route**: *checked* (default)

  .. note::

     ``Pass to Next`` tells MailTrigger **not** to stop after this route.
     If you enable it, other routes that also match will run afterwards.


.. image:: images/tutorial/forward/route.png
      :width: 600px
      :align: center
      :alt: Rule creation

|

.. image:: images/tutorial/forward/route_action.png
      :width: 600px
      :align: center
      :alt: Rule creation


.. note::

   ✅ **Testing Routes**

   After creating a Route, click the **Test** button beside the Route.
   Enter a test email and run the test. MailTrigger will execute all the Actions
   inside the Route, and return detailed execution results for each one
   (including whether they succeeded or failed).

   ⚠️ Like Action tests, Route tests will **really perform** the configured actions
   (e.g. send emails, notify chats), so it’s useful for confirming that your workflow
   behaves exactly as expected.

5. Verify Route Order
~~~~~~~~~~~~~~~~~~~~~

In **Routes → Route Configuration** you should now see two routes:

#. **SMTP to Origin** (default created when the domain has valid MX records)
#. **Payment-Issue → Alice** (your new one)

Drag **SMTP to Origin** *above* the new route.
This sends the original e-mail first, then, if it matches the keyword,
triggers the forward copy to Alice.


.. image:: images/tutorial/forward/route_order.png
      :width: 600px
      :align: center
      :alt: Rule creation

.. _quick-test:

6. Quick Testing (Command Line)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Windows (PowerShell)
^^^^^^^^^^^^^^^^^^^^

::

   Send-MailMessage -From "devops@example.com" `
     -To "support@example.com" `
     -Subject "New payment issue" `
     -Body "This issue is related to billing." `
     -SmtpServer "smtp.mailtrigger.app" `
     -Port 587 -UseSsl `
     -Credential (
         New-Object PSCredential "devops@example.com" `
             (ConvertTo-SecureString "YOUR_MAILBOX_PASSWORD" -AsPlainText -Force)
       )

Linux (swaks)
^^^^^^^^^^^^^

To install swaks, please refer to the `Official Installation Guide <https://www.jetmore.org/john/code/swaks/installation.html>`__.

::

   swaks --to support@example.com \
         --from devops@example.com \
         --server smtp.mailtrigger.app \
         --port 587 --auth LOGIN \
         --auth-user devops@example.com \
         --auth-password YOUR_MAILBOX_PASSWORD \
         --tls \
         --data "Subject: New payment issue\n\nThis issue is related to billing."

These commands simulate a real e-mail being sent from ``devops@example.com``
with “payment” in the subject. If your route is configured correctly:

* A copy will be delivered to **support@example.com**
* A second copy will be forwarded to **alice@example.com** (via your Forward Action)

.. note::

   The password used here is the one you set for ``devops@example.com``
   when creating the mailbox inside MailTrigger.

7. Sample GitHub Workflow
~~~~~~~~~~~~~~~~~~~~~~~~~

Below is a minimal workflow that sends an e-mail whenever an Issue is opened.
It uses the community action **send-email**
<https://github.com/marketplace/actions/send-email>.

.. code-block:: yaml

   name: Notify Support on Issue
   on:
     issues:
       types: [opened]

   jobs:
     email:
       runs-on: ubuntu-latest
       steps:
         - name: Send e-mail
           uses: dawidd6/action-send-mail@v3
           with:
             server_address: smtp.mailtrigger.app
             server_port: 587
             secure: true
             username: devops@example.com
             password: ${{ secrets.MT_DEVOPS_PASSWORD }}
             from: devops@example.com
             to: support@example.com
             subject: "New Issue: ${{ github.event.issue.title }}"
             body: ${{ github.event.issue.body }}

*Store the mailbox password in a GitHub Secret (`MT_DEVOPS_PASSWORD`).*

What Happens Now?
-----------------

* Any Issue opened on GitHub triggers the workflow which sends an e-mail
  **from** ``devops@example.com`` **to** ``support@example.com`` via MailTrigger.
* MailTrigger’s default **SMTP to Origin** route relays that message
  through your real SMTP host.
* If the subject contains the word *payment*, the message **also** matches
  your ``Payment-Issue → Alice`` route, which forwards a copy to
  ``alice@example.com``.


Alternative Setup: Trigger Routes via Built-In Mailbox
-------------------------------------------------------

In the previous example, the GitHub workflow sends emails directly to ``support@example.com``.
MailTrigger uses that mailbox to decide whether to forward messages to Alice.

However, there’s an alternative approach that does **not require modifying your GitHub workflow at all**.

Instead of changing the sender address or editing workflow files,
you can simply create a **forwarding rule** inside ``support@example.com``
to automatically redirect all emails to a built-in MailTrigger mailbox, such as ``bob@mailtrigger.app``.


How This Works
~~~~~~~~~~~~~~

When ``bob@mailtrigger.app`` receives a forwarded email,
MailTrigger will match it against a new route — similar to the earlier one, but scoped to this mailbox.

You can use the following setup:

**Rule**

- **Receiver =** ``bob@mailtrigger.app``
- **Subject contains** ``payment``

.. image:: images/tutorial/default_mailbox/rule.png
      :width: 600px
      :align: center
      :alt: Rule creation

**Action**

- Forward to ``alice@example.com``

**Route**

- Bound to the **bob@mailtrigger.app** mailbox
- Matches emails forwarded from Support
- Triggers the same **Forward to Alice** action

.. image:: images/tutorial/default_mailbox/route.png
      :width: 600px
      :align: center
      :alt: Rule creation

This approach lets you use MailTrigger **without needing to modify your GitHub workflow file**.
All you need to do is configure ``support@example.com`` (within your mail provider or server settings)
to automatically forward all incoming GitHub issue notifications to ``bob@mailtrigger.app``.

Why This Might Be Useful
~~~~~~~~~~~~~~~~~~~~~~~~

- Your GitHub setup is managed by another team or can't be easily changed
- You want to experiment with MailTrigger without touching production workflows
- You prefer to keep MailTrigger's logic completely isolated

This is a flexible alternative that still gives you full MailTrigger functionality —
routing based on content, triggering multiple actions, and integrating with downstream tools.



Enhancement: Add Telegram Alerts for Alice
------------------------------------------

Story: Alice Checks Telegram More Than Email
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Although Alice now receives “payment” Issue e-mails in her inbox, she usually
relies on Telegram for real-time alerts.  By adding a **Telegram Action** to
the *Payment-Issue → Alice* route, MailTrigger can push the same notification
to her Telegram chat the moment the e-mail arrives.

Goal & Expected Outcome
~~~~~~~~~~~~~~~~~~~~~~~

* Keep forwarding payment-related Issues to **alice@example.com** *(e-mail)*.
* **Simultaneously** send a Telegram message to Alice’s chat so she never
  misses an urgent billing Issue.

Steps to Add Telegram Notifications
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

STEP 1: Obtain Alice’s Bot Token & Chat ID
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To use the Telegram Action, Alice needs her own ``botToken`` and ``chatId``.
For how to obtain these, see the :ref:`telegram-action` section.

STEP 2: Create the Telegram Action
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1. **Name**: ``Notify Alice (Telegram)``
2. **Action Type**: *Telegram*
3. **Parameters**

   - ``botToken`` : ``<AliceBotToken>``
   - ``chatId``   : ``<AliceChatId>``
   - ``title``    : *default – Issue subject*
   - ``body``     : *default – Issue body*


.. image:: images/tutorial/telegram/action.png
      :width: 600px
      :align: center
      :alt: action creation

|

.. image:: images/tutorial/telegram/action_param.png
      :width: 600px
      :align: center
      :alt: action_param creation

STEP 3: Attach the Action to the Existing Route
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1. Open the **Route** named **Payment-Issue → Alice** that you previously built.
2. Drag **Notify Alice (Telegram)** into the *Actions* list
   **after** ``Forward to Alice``
   (your route now contains **two** actions).
3. Set **Execution Mechanism** to **Parallel** so the e-mail forward and
   Telegram notification run at the same time.

   .. note::

      *Sequential* runs actions one after another.
      *Parallel* runs them concurrently and is ideal when the actions are
      independent—as in this case.

4. Leave **Pass to Next Route** unchanged (optional).


.. image:: images/tutorial/telegram/route_action.png
      :width: 600px
      :align: center
      :alt: route_action creation

Quick Test
^^^^^^^^^^

Refer to the previous :ref:`quick-test` commands. Send a manual e-mail containing “payment” in the subject. You should observe:

* **support@example.com** receives the original Issue e-mail.
* **alice@example.com** receives a forwarded copy.
* Alice’s Telegram chat receives an instant bot message with the Issue details.

Your *Payment-Issue → Alice* route now delivers alerts by **both e-mail and
Telegram**, ensuring Finance sees them right away.

.. |botfather_link| raw:: html

   <a href="https://core.telegram.org/bots#6-botfather" target="_blank">Telegram BotFather documentation</a>

.. |chatid_link| raw:: html

   <a href="https://core.telegram.org/bots/api#getupdates" target="_blank">getUpdates API</a>
