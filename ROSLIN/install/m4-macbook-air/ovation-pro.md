# Installing Ovation Pro for your own use

Ovation Pro is a desktop publishing program for RISC OS, written by David
Pilling. ROSLIN runs it through its ARM emulator, as you can see in
[our picture](gallery/ovation.md).

**It is not part of ROSLIN, and it is not in our packages.** It belongs to its
author, who gives it away on his own web site. We do not have his permission to
pass copies on, so you download it from him, for your personal use. Please do
not pass your copy on, or put it on a web site, without his permission.

---

## 1. Installing it

You need ROSLIN running, with a network. The package is about 6 MB.

1. In !Browser, open
   [the author's page for the RISC OS version](https://www.davidpilling.com/wiki/index.php/OvationProR).
2. Click the link to download the complete Ovation Pro package. The file is
   `OvationPro.zip`, and it goes into `Home.Downloads`.
3. Create a directory for it in your Home, for example `Home.Programs`.
4. Open `Home.Downloads` and double-click `OvationPro/zip`. The archive opens as
   a directory. Open `DavidPilling32`, and then `OvationPro`.
5. Drag `!OvnPro` from there to `Home.Programs`. In the archive it looks like an
   ordinary directory, and its own icon appears when the copy is finished. Copy
   the whole of it, and not only its contents.
6. Double-click `!OvnPro` in `Home.Programs`. Its icon appears on the icon bar.
   Click it to open a new document.

---

## 2. If it does not start

- **Run your copy in Home.** ROSLIN does not run programs that are in the
  Downloads directory, so copy it out of there first.
- **Take the archive apart on ROSLIN.** Each file in it has a RISC OS type, and
  other computers lose the types. Ovation Pro will not start without them.
- **Use version 2.78.** This is the version in the package, and the one we have
  used. You do not need the separate upgrade on the same page.

---

## 3. Using it

In !Books, open *ROSLIN Applications* and read the guide to Ovation Pro. It
covers a first document, styles, frames, printing to PDF, and moving documents to
and from !Publish. The author's own manual and tutorial are in the same package,
in `DavidPilling32.Documentation`.

Impression Style works in a similar way, but it needs a copy that you already
own. Its guide is in the same book.

Back to [ROSLIN on the M4 MacBook Air](README.md).
