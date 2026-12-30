# !ChangeFSI

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!ChangeFSI**

RISC OS's own picture converter. Give it a picture of almost any kind, such as a TIFF, GIF, BMP, PCX or an old Acorn digitiser file, and it makes a sprite, a JPEG or a PNG. It can scale, turn and sharpen the picture on the way.

![!ChangeFSI: a JPEG of a sunset, turned into a sprite](pictures/changefsi.jpg)

## How to start

1. Open !ChangeFSI from the Media tab of !Launch. Its icon appears on the icon bar.
2. Open `Documents.Samples.Gallery.Pictures`, in Home.
3. Drag `GreatWaveTIFF` to the !ChangeFSI icon. The converted picture opens in a window.
4. Click MENU on the picture and choose `Save image`. Drag the icon to a Filer window.

## Common tasks

These are on the icon bar menu. Choose `Reprocess` afterwards to make the picture again with the new settings.

| To do this | Do this |
| --- | --- |
| Choose what kind of file it makes | `Sprite output`, `JPEG output` or `PNG output` |
| Make the picture smaller | `Scaling`, then Scale 1:2 1:2 for half the size, or Custom for a size in pixels |
| Keep its shape in a custom size | tick Lock picture aspect in `Scaling` |
| Turn or mirror it | `Scaling`, then Rotate or Mirror |
| Make it grey | Monochrome, in the box of the output you chose |
| Make it crisper | Pre-sharpening, in `Processing` |
| Keep the settings for next time | `Save choices` |

`Source info` and `Image info`, in the menu over the picture, describe the file you gave and the picture that was made.

## Advice

- **Choose the output before you drop the file.** The picture is made for that kind of file. If you forget, change the setting and choose `Reprocess`.
- **Give a size in pixels with the two left boxes.** In Custom, fill in the left x and y boxes and leave the right ones empty.
- **Try 20 for sharpening.** RISC OS's guide says that 24 makes up for the blur that dithering adds, and 20 is noticeably sharp. Lower numbers sharpen more.
- **Save as JPEG once, at the end.** Each new JPEG of a JPEG loses a little. Use a sprite or a PNG while you are still working.
- **Watch your JPEGs after you have run it.** A double-click on a JPEG or a TIFF then opens it in !ChangeFSI. To work on a photograph, drag the file to [!Palette](palette.md) instead.

## More

- Its own guides are inside it: hold Shift, double-click !ChangeFSI and open `Documents`. `Formats` lists every kind of picture it reads, and `DesktopUse` explains each option.
- [!Palette](palette.md) edits photographs, and [!Paint](paint.md) edits sprites.
