# !HardKey

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!HardKey**

!HardKey protects your files with a hardware key: a small USB device with a PIN that you touch to say yes. Home is then encrypted, and opens only with the key, or with a recovery code that you keep on paper. Any FIDO2 key with a PIN and the hmac-secret extension will do.

![!HardKey: a Home with no key enrolled yet](pictures/hardkey.jpg)

## How to start

1. Put your key in, and open !HardKey from the Settings tab of !Launch. The window says whether Home is protected, and describes the key plugged in now.
2. Click "Enrol a hardware key...". There are seven steps, a window each.
3. Read what it will do. It says how long your Home will take to encrypt.
4. Choose a PIN of six characters or more for the key, or type the one it has.
5. Touch the key twice, when its light flashes.
6. Write down the recovery code. Click "I copied the code" when you have.
7. Choose a disc for a copy of Home, or No copy.
8. Click Restart now. At the start, type the PIN and touch the key.

Home is encrypted where it is, during that start, with the time left on the screen. From then on every start asks for both.

## The other tasks

| Button | What it does |
| --- | --- |
| Change PIN... | the current PIN, and the new one twice |
| New recovery code... | makes a new code. The old one then opens nothing |
| Remove a key... | asks for the other key's PIN, or the recovery code |

With a key enrolled, the screen locks half a minute after it goes dark. It locks at once when you shut the lid or press Ctrl-Alt-L.

## Advice

- **Have two keys if you are about to install ROSLIN.** [!Install](install.md) offers a second key when it makes Home, and that is the only time to enrol one. Carry one, and leave the other in a drawer. If one is lost the other still opens the machine, and Remove a key... takes the lost one away. A key that you remove cannot be replaced until ROSLIN is installed again.
- **Keep the recovery code away from the machine, on paper.** If your keys are lost, only the code opens Home. The window has a Print button, and a photograph on your telephone will do.
- **Take the copy of Home if you have a disc for it.** Every file is copied and checked.
- **Keep a laptop on the mains for the first start.** Encrypting about 900 GB takes some three hours. If it is cut off, it carries on at the next start.
- **Do not guess at the PIN.** The key itself locks after 8 wrong ones. The window says how many tries are left.
- **Check the kind before you buy.** An older U2F key has no PIN and will not do.
- **To change your mind, click Cancel at the copy of Home or before.** The last window has only Restart now and Later, and Later still encrypts Home at the next start.

## More

[The hardware key](../manuals/prm/vol4/07-hardkey.md) in the reference manual has the start, the lock screen and the recovery in detail. Your passwords are in [!Keyring](keyring.md), which opens with the same key.
