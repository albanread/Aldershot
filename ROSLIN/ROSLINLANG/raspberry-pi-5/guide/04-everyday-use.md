# 4. Everyday use

## 4.1 The screen

ROSLIN uses the size that the screen prefers. On our 4K screen this is 3840 by 2160 at
60 Hz, and the desktop is 1920 by 1080 at double size, so text is as sharp as the
screen allows. !Display, on the icon bar, changes the size.

The screen goes dark after ten minutes with no key pressed and no movement of the
pointer. Any key, or a movement of the mouse, lights it again. The Screen section of
!Appearance sets how long.

## 4.2 Sound

The board has no headphone socket. The sound is sent to the screen through HDMI, so the
screen needs speakers or a socket for them.

The sound starts at a low level. !Battery has a window with the sound's level and a
**Mute** button, which can be used although the board has no battery. !Appearance turns
the sound on and off, under Sound.

## 4.3 The network

- **Ethernet.** Connect the cable. ROSLIN asks the network for an address, and nothing
  needs to be set.
- **Wi-Fi.** Open !Network, which is in the launcher's Settings tab. Choose your
  country, because the channels that the radio may use depend on it. Then click on the
  gear beside *Wi-Fi*, choose your network, type its passphrase and click on **Join**.
  ROSLIN joins the same network again the next time it starts. If you tick *Remember the
  key in the keyring*, it does so when you have opened the keyring. Otherwise the
  passphrase is kept on the card without encryption.
- **Both together.** The cable is used while it is connected, because it is quicker.
  Otherwise ROSLIN uses the Wi-Fi.

!Network also shows the board's address.

## 4.4 Heat

The fan starts when the processor reaches about 50 °C and stops when it is cooler. It is
off for most of the time.

ROSLIN also watches the temperature. When it approaches 80 °C, ROSLIN slows the
processor until it is cooler. Ours has a fan, and
never needed this. With a 3D game running and all four cores busy it stayed below 60 °C.

!Performance, in the launcher's Tools tab, shows the temperature, the speed of each core,
the memory in use, and which programs are the busiest.

## 4.5 Logging in from another computer

If the card was built with your ssh key, you can log in to the control shell on port 2222.
The user name is always `box`:

```
ssh -p 2222 box@ADDRESS
```

`ros` lists the commands that ROSLIN adds. For example, `ros version` shows the release,
`ros log` shows the log, and `ros reboot` restarts the board.

Next: [5. Games, films and speed](05-games-films-and-speed.md).
