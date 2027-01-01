# !Postbag

!Postbag shows the mail on your provider's server, and lets you write, find and send mail. Your mail stays on the server. Only a small part of what you last looked at is kept on this machine, so that it opens immediately and can be read without a network.

## The first five minutes

1. Double-click `Apps.Internet.!Postbag` and click Add an account. `Apps.Settings.!Email` opens the same window.
2. Type your address and an app password, and click Sign in. For Gmail, see below for how to create one.
3. Your mailboxes open, with the number of unread messages after each. Double-click Inbox.
4. Double-click a message to read it. Space moves down a page, and then to the next message.
5. Press Ctrl-R, type a reply, and press Ctrl-Return to send it.

![Mailboxes, an inbox and a message](../pictures/postbag-01.jpg)

## Common tasks

### Making an app password for Gmail

Google does not allow a mail program to sign in with your own password. Instead it creates a second password of sixteen letters for one program. You can revoke it at any time, and your own password is not changed.

1. Turn on 2-Step Verification for your Google account, if it is not already on. Google issues app passwords only to accounts that have it.
2. Click Get an app password in !Postbag's window. It opens `https://myaccount.google.com/apppasswords` in the browser.
3. Type a name, such as Postbag, and click Create.
4. Type the sixteen letters in !Postbag's window. Spaces are ignored.

The password is kept in the keyring. Untick Keep the password in the keyring if you want to type it each time.

To change the password, your name or your signature later, run !Email, choose the account and click Change.

### Other providers

Type the address and the password. If !Postbag knows the provider's servers it continues. Otherwise it asks for their names, which are on the provider's help pages. Outlook and Hotmail do not work yet, because Microsoft does not accept passwords from mail programs.

### Files

Files attached to a message are shown at its foot. Double-click one to open it, or click Save to keep it. To send files, drop them on the window of the message you are writing. To remove one, click on it and press Delete.

### Finding a message

Press F4 in a mailbox and type some words. The server performs the search, so the whole mailbox is searched and not only what is shown. Gmail accepts the same words as its own search box: `from:marion`, `has:attachment`, `before:2026/01/31`.

To repeat a search often, choose Keep this search from the menu over the results, and give it a name. It then appears under your mailboxes, where you can double-click it to search again.

### Being told of new mail

Open Choices from the menu over the icon. Show new mail in a small window shows who a message is from, and closes by itself after six seconds. Click it to read the message. Make a sound for new mail rings the desktop's bell. Both are off until you tick them.

### Moving and removing

- Drag messages to a mailbox to move them, or hold Shift to copy them.
- Delete moves them to the Bin. Archive removes them from the mailbox but keeps them. At Gmail they are in All mail.
- Ctrl-Z undoes the last action.
- The menu over your mailboxes creates a new one, and renames, removes and empties them. A mailbox you remove is moved to the Bin with its messages. Emptying the Bin or Junk is permanent.

### Gmail's labels

Each label is shown as a mailbox, and a message can have several. Selection > Label in the menu ticks the labels the message has. Click one to add or remove it.

### Several accounts

Accounts, in the icon's menu, adds another. All inboxes, above your mailboxes, shows the new mail of all accounts. A message dragged to another account's mailbox is copied there, and the original is moved to its own account's Bin. Undo does not reverse this.

### Messages made as pages

A newsletter is shown as a page, if !NetSurf is in Apps. Pictures held on somebody's server are not fetched until you click Show pictures, because fetching them tells the sender that you read the message. Nothing in a message can run. The foot of the window shows where the link under the pointer leads. Click a link to open it in the browser. If the words of the link name another site than the one it goes to, !Postbag tells you and asks first. The page is laid out to the width of the window. If it cannot be made that narrow, it scrolls sideways. A subject, a name or a link too long for the window ends in "...". Make the window wider to see more of it.

### Writing

- Ctrl-B makes text bold and Ctrl-T makes it italic, either the selection or what you type next. A message with neither is sent as plain text.
- F3 saves the message in Drafts, on the server. A message you are writing is saved there every minute.
- A message waits for ten seconds before it is sent. Until then, Undo Send under your mailboxes recalls it. The number of seconds is set in Choices, and 0 sends immediately.
- Without a network, a message waits in Waiting and is sent later.

### The address book

The people are in !Contacts, which !Daybook has with your calendar. The first time !Daybook starts, it moves those in this address book there. After that, Address book opens !Contacts, Add to address book opens the person's card in it, and To offers the people it has. They are described in [!Daybook and !Contacts](daybook.md). Until !Daybook has been started, !Postbag has an address book of its own, which works like this.

Choose Address book from the menu over the icon. Click Add, or choose Add to address book from the menu over a message somebody sent you.

- As you type a name in To, Cc or Bcc, the people who match are listed, both those in the address book and those you have written to before. Click one, or press Return for the first.
- A group's name typed in To is replaced by everybody in the group. They see each other's addresses. Type it in Bcc if they should not.
- Drop a file of vCards on the address book to add the people in it. Telephones and other mail programs can produce such a file. F3 saves the selected people, or everybody, as vCards.

### Invitations and cards

A message may have a calendar file or a card with it, such as an invitation to a meeting. Put in Daybook, beside the files of the message, shows what is in it, and puts it in your calendar or among your people if you say so.

### Mail files

Save, in a message's menu, creates a mail file. Double-click one to read it, or drop it on your mailboxes. It remains a file, and is not copied to a server.

## Keys

| Key | What it does |
| --- | --- |
| F1 | this page |
| F3 | save the message: as a file, or in Drafts |
| Print | print the message as text |
| F4 | find messages in this mailbox |
| F5 | check for new mail now |
| F8 | write a new message |
| Space | the next page, then the next message |
| Up, Down | the previous or next message |
| Ctrl-R, Ctrl-Shift-R | reply, or reply to everybody |
| Ctrl-L | forward it to somebody else |
| Ctrl-G | flag it, or remove the flag |
| Delete | move it to the Bin |
| Ctrl-Z | undo the last action |
| Ctrl-B, Ctrl-T | bold, italic |
| Ctrl-Return | send |

## Mail when !Postbag is not running

!Postbag checks for mail while it is on the icon bar. To have mail handled all the time, tick **Fetch mail when Postbag is not running** in Choices and click Save. Mail is then handled from when the machine starts until it shuts down. Waiting messages are sent, and your new mail is ready when you open !Postbag. This does not notify you of new mail by itself.

This is a service. !Services shows it as Postbag, reports how many messages are unread, and can stop it. Keep the password in the keyring, because a service cannot ask you for it. While the keyring is locked the service waits, and it continues when you unlock it.

If you remove the tick, mail is checked only while !Postbag is running.

## If something goes wrong

- **The password is refused.** For Gmail, check that it is an app password, and that 2-Step Verification is still on, because turning it off cancels every app password. Click Sign in again in Accounts.
- **An account has a red lamp.** Choose it in Accounts and click Log. The log shows which servers are used and what they answered. It contains no password.
- **It asks whether a message was sent.** The connection broke at the very end, and the server does not say whether it accepted the message. Look in Sent, or ask the person. !Postbag never sends a message twice by itself.
- **A page looks wrong.** Show as text, in the menu, shows its words only. Open in !Browser shows it there.

## What is on this machine

This machine keeps the messages and lists you last looked at, up to the size set in Choices (50 MB at first), your address book, and messages waiting to be sent. Empty now, in Choices, discards what was looked at. Removing an account removes everything belonging to it from this machine, and nothing from the server.
