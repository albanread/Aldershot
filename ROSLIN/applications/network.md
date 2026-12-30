# !Network

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Network**

!Network shows how your machine reaches the network, and sets it up: Wi-Fi, Ethernet, the folders that other computers share, and the clock. A picture at the top has this machine, the router and the Internet, with a green line wherever there is a way through.

![!Network: the wired network, the shares and the time, each with its state](pictures/network.jpg)

## How to start

1. Open !Network from the Settings tab of !Launch.
2. Click the gear beside Wi-Fi.
3. Beside Country, click Change..., choose the country you are in and click Set.
4. Click your network in the list, type its passphrase and click Join.

The lamp in the Wi-Fi row turns green when you are joined and have an address. A cable needs nothing: plug it in, and the Ethernet row shows its address.

## The common tasks

| To do this | Do this |
| --- | --- |
| see what you type for the passphrase | click the eye beside the field |
| turn the radio off | the switch in the Wi-Fi box |
| have a network forgotten | go to it with Up or Down, and click Forget. A click on it would join it |
| use a fixed address | the gear beside Ethernet: address, netmask and gateway, then Set |
| use a shared folder | the gear beside Shares: a disc name, the address as `//server/share`, the user and the password, then Connect |
| set the time zone | the gear beside Time: choose a place in the list, then Set |

A share is a disc on the icon bar for as long as it is connected.

## Keys in the Wi-Fi box

| Key | What it does |
| --- | --- |
| Up, Down | move along the networks |
| Return | join the one marked |
| Delete | forget it |
| Escape | close the box |

## Advice

- **Set the country first.** Until you do, the radio uses only what is allowed everywhere, and some networks may not be found.
- **Tick "Remember the key in the keyring".** With no keyring, the passphrase is kept on the disc without protection. The first time, you are asked to make the keyring, and then you click Join again.
- **Tick "Remember the password" for a share that you use every day.** It is then connected again after each start, when the keyring is open.
- **Read the picture from left to right when something fails.** A green line to the router, and none to the Internet, means that your machine is right and the trouble is further out.
- **If a cable and Wi-Fi are both connected, the cable is used first.** The Wi-Fi row says so. Leave both, and you can pull the cable out.
- **Leave the user empty to try a share as a guest.** If the server refuses, it wants a name and a password.
- **A place in the time zone list only has to agree with your clocks.**

## More

Passwords are kept in [!Keyring](keyring.md). What other machines may reach on yours is in [!Services](services.md). To move files between a share and your disc, try [!Ferry](ferry.md).
