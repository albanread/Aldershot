# !Keyring

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Keyring**

!Keyring keeps the passwords of your shares, Wi-Fi networks and mail accounts in one locked file. You open it once, and programs then fetch what they need. If a program that you have not allowed asks for a password, !Keyring asks you first.

![!Keyring: the offer to make a keyring](pictures/keyring.jpg)

## How to start

You need not start it at all. The first time you tick a box such as "Remember the password", the keyring is made. To make it now:

1. Open !Keyring from the Settings tab of !Launch.
2. Click "Make the keyring".
3. Type a passphrase, and type it again.

From then on, the desktop asks for the passphrase once at each start. "Not now" puts it off, and the shares and Wi-Fi that need a password wait until you unlock it.

## The window

It says whether the keyring is locked, and lists what is kept: what each thing is for, the user's name, and which program uses it. The passwords themselves are never shown. The button at the foot is Lock or Unlock....

## When a program asks

| Answer | What happens |
| --- | --- |
| Allow once | the program gets this password, this time |
| Always | it gets it from now on without a question |
| Deny | it gets nothing |

## With a hardware key

On a machine whose Home is protected by a hardware key there is no passphrase. The key's PIN and a touch open the keyring, and it locks and opens with the screen. If you made the keyring earlier, you type its passphrase one last time while it moves to the key.

## Advice

- **Write the passphrase down and keep the paper away from the machine.** Nobody can find it again if it is forgotten, and the passwords in the keyring go with it.
- **Answer Always only when you know why the program asks.** The question names the program. One that you are using now, and that needs that password, is right. One that you have only just copied to your disc is not.
- **Return and Escape both mean Deny.** The question can open while you are typing, so nothing is allowed by accident. If you denied by mistake, ask the program again.
- **With a passphrase, it locks itself after 15 minutes in which no password was used.** If a share will not connect, look here first.
- **Click Lock before you lend the machine to anybody.**
- **With a hardware key, read the line in the window.** If it says that the keyring has no recovery, make a new recovery code in !HardKey. Otherwise a lost key loses the passwords.

## More

[The keyring](../manuals/prm/vol4/05-network-settings-and-keyring.md) in the reference manual says how a program uses it. See also [!Network](network.md), [!Email](email.md) and [!HardKey](hardkey.md).
