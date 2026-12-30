# !Printers

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Printers**

!Printers finds the printers on your network, chooses the one that every program prints to, and shows the jobs that are waiting. One printer is always there: it makes PDF files, so you can print with no printer in the house.

![!Printers: the PDF file printer, and the button that finds others](pictures/printers.jpg)

## How to start

1. Open !Printers from the Settings tab of !Launch. Its icon appears on the icon bar, with the name of the printer in use under it.
2. Click the icon. Each card is a printer.
3. Click your printer's card. It gets the tick, and every program now prints to it.
4. Choose the paper: A4, Letter, A3 or A5.
5. Click Test page.

If your printer is not shown, switch it on, wait until it is ready, and click Find.

## The common tasks

| To do this | Do this |
| --- | --- |
| print a file | drag it to the icon |
| see the jobs | click the icon with ADJUST |
| stop a job | choose it in the queue, and click Cancel |
| send a failed job again | choose it, and click Try again |
| tidy the list | Clear done |
| make a PDF file | choose the PDF file card, and print |

## Files

Text, command, sprite and PDF files are printed by !Printers itself. A sprite file has one sprite to a page. Any other type is offered to the programs that are running, and the one that knows it does the printing. The PDF printer puts its files in the folder PrintOut in Home, named after the job.

## Advice

- **Print to PDF first when a job is long.** Open the file with [!PDF](pdf.md) and see the pages before you spend the paper. A second job of the same name gets a number, so the first is not lost.
- **Look at the name under the icon before you print.** It is the printer that will be used, whatever program you are in.
- **Set the paper before you lay out a page.** Every job is laid out for the paper chosen here. If you change it later, look at the page ends of your document again.
- **If a file will not print, open its program and try again.** !Printers can only ask the programs that are running.
- **Read the Notes column when a job fails.** It has the reason. Then put it right, choose the job and click Try again. You need not print it again from the program.
- **A printer that is never found can be given by its address.** Use `*PrintTo` in [!TaskWin](taskwin.md) with the printer's `ipp://` address.

## More

[Printing](../manuals/prm/vol3/05-printing.md) in the reference manual has the formats and the commands, and [the chapter on commands](../manuals/prm/vol1/05-commands.md) has `*PrintTo` and `*Printers`.
