# !Stowage

!Stowage looks after the applications that are part of the system. With it you can remove the ones you do not use and get their disc space back, put them back later, add applications of your own, and update one with a newer version.

## The first five minutes

1. Open !Stowage. It is in Settings in !Launch.
2. The Applications page shows what the system contains, the largest first. Each one has its picture, its size and a few words about it.
3. Click an application that you do not use. Its box is ticked, and the bottom of the window shows how much space you would get back.
4. Click **Remove...**. !Stowage says what will go, and asks. Click **Remove**.
5. Open the **Removed** page. The application is there, and **Put back** returns it to the system.

![The Applications page, with a language and what goes with it ticked](../pictures/stowage-01.jpg)

## Common tasks

### Choosing what to remove

Type a few letters in **Find** to see only the applications whose name or description contains them. The first menu beside it shows one kind alone, such as languages or games. The second sorts them by size or by name.

Click an application to choose it, and click it again to change your mind. **Choose none** clears every tick.

Some applications need another one. The editor for a language cannot work without the language, for example. When you choose a language, !Stowage also ticks everything that needs it, names those applications, and gives the size of all of them together.

### Applications that must stay

The applications under **Must stay** are needed by the system. Each one says why. Click it to read the whole reason.

### Removing

!Stowage keeps a copy of each application in a directory called Removed in Home. If you want the space in Home too, untick **Keep a copy in Home.Removed**. The application can then only come back with an update of ROSLIN.

Your documents and your choices are not touched.

An application that is running is not removed. Save your work, quit the application, and choose **Remove...** again.

If Home does not have room for the copy, !Stowage says how much is needed.

![The question before anything is removed](../pictures/stowage-02.jpg)

### Putting an application back

Open the **Removed** page, click the application and click **Put back**. If it needs another application that you also removed, that one comes back with it. Both are ready to use at once.

The page also lists applications that you removed without keeping a copy. Click one, then **Bring at the next update**, and the next update of ROSLIN will include it.

### Deleting a copy

Click the copy on the **Removed** page and click **Delete...**. You can also open the Removed directory and delete the copy in the Filer.

![The Removed page](../pictures/stowage-03.jpg)

### Adding an application

1. Open the directory that contains the application.
2. Drag the application to the !Stowage window.
3. !Stowage checks that it is complete and is made for this machine's processor. It shows the version, size and date.
4. Click **Add**.

An application in the system is trusted: it can read and change everything in your Home. Only add applications from people you trust.

### Updating an application

Drag the newer version to the !Stowage window in the same way. !Stowage shows both versions. Click **Update**. The old version is kept in Home.Removed, so you can go back to it: the **Removed** page shows when each copy was removed, and its version if the application states one.

![A newer version of an application, ready to take the place of the old one](../pictures/stowage-04.jpg)

## Updates of ROSLIN

An update of ROSLIN respects your changes:

| What you did | What an update does |
| --- | --- |
| You removed an application | It stays removed. |
| You added an application | It is left alone. |
| You updated one of ROSLIN's applications | Your version is left alone. |

If you updated one of ROSLIN's applications and would like ROSLIN's version again, click it on the **Removed** page and then click **Bring at the next update**.

## Tips

- The C tools and the languages take the most space. Together they are more than half of what can be removed.
- If you remove !Browser, web links open in !NetSurf.
- The system is only open to changes for the few seconds that a change takes. If the power fails during a change, the machine finishes it the next time it starts.
- On a machine where Home and the system share one disc partition, the space comes back when you delete the copy.
