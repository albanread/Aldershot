# 7. The control shell

The control shell is a way in to ROSLIN over the network, with ssh, on port
2222. It is a Linux shell, for people who know one: mending, looking at logs,
copying files. You do not need it to use ROSLIN.

It is off until you turn it on, and its port is shut. Turning it on takes two
steps: you offer it an ssh key of yours, and then you say yes in !Services, at the
Mac itself. There is no password: a key is the only way in.

Whoever holds a key you let in can read and change everything in ROSLIN.

## 7.1 Offering your key

You need an ssh key pair on the computer you will log in from. `ssh-keygen -t
ed25519` makes one. The public half is the file `~/.ssh/id_ed25519.pub`.

Put the public key on the SSD's EFI partition, as a file named exactly
`authorized_keys` in a folder `ROSLIN`. That offers the key and does no more:
nobody can log in with it until you turn the shell on
([section 7.2](#72-turning-it-on)).

The EFI partition is FAT, but no computer shows it without being asked:

- **macOS**, in Terminal: find the SSD's first partition with
  `diskutil list external physical` (as `disk4s1`), then
  `sudo diskutil mount disk4s1`. It appears as `/Volumes/EFI`. Afterwards,
  `diskutil eject disk4`.
- **Linux:** mount the SSD's first partition, as in
  `sudo mount /dev/sdb1 /mnt`, and `sudo umount /mnt` afterwards.
- **Windows**, in a Command Prompt run as administrator:
  `diskpart`, then `list disk` and `select disk N` (the SSD, by its size), then
  `select partition 1` and `assign letter=S`. The partition is drive S: until
  you type `remove letter=S` and `exit`. Windows hides the folder in Explorer, so
  copy with the Command Prompt: `mkdir S:\ROSLIN`, then
  `copy %USERPROFILE%\.ssh\id_ed25519.pub S:\ROSLIN\authorized_keys`. Do not
  save the key with Notepad, which adds `.txt` to its name.

## 7.2 Turning it on

1. Start the Mac from the SSD. If ROSLIN was running when you put the key on the
   SSD, restart it.
2. Open **Apps** in System, then **!Services**, and click its icon on the icon
   bar. Choose **Remote shell**.
3. Your key is in the list, with its name and fingerprint. Check that it is yours,
   and that there is no other. `ssh-keygen -lf ~/.ssh/id_ed25519.pub` shows the
   fingerprint on the computer you made it on.
4. Click **Turn on...**, read the question, and click **Turn on**.

ROSLIN copies the key into Home. The shell is then on at every start, until you
click **Turn off** in the same place, which also takes the key out of Home.

**When installing on the Mac's disc**, the installer carries the key to the new
disc if the shell is on. If it is off, it is off there too. From the control
shell, `roslin-install --ssh-key FILE` names a key of its own.

## 7.3 Logging in

Type `ssh -p 2222 box@ADDRESS`. `box` is the control shell's user, the same on
every ROSLIN, and ADDRESS is the Mac's address on your network. Your router's
list of the machines on its network has it.

The first time, ssh shows the Mac's host key, which this Mac made for itself at
its first start: say yes. Type `ros` for the commands ROSLIN adds, such as
`ros status`, `ros log` and `ros poweroff`.

ROSLIN's firewall lets the control shell in from your own network only.

Next: [8. If something goes wrong](08-if-something-goes-wrong.md).
