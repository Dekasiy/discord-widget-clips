# Discord Widget Clips

Put your own video or GIF in the Clips widget on your Discord profile. Drag a file onto a `.bat`, restart Discord, and it shows up in the widget's clip list. Discord itself only offers clips it recorded in a game.

Works on Windows with the regular Discord app. You don't need Vencord, BetterDiscord or any other client mod.

## Install

1. Click the green Code button, then Download ZIP. Unpack it into any folder.
2. Install Python and ffmpeg. Open PowerShell and run these one at a time:

```powershell
winget install Python.Python.3.12
```

```powershell
winget install Gyan.FFmpeg
```

3. Check that Discord has a Settings > Clips page and that your Videos folder contains `Discord Clips`. If your clips are stored somewhere else, the tool asks for the path once.

## Make a clip

1. Drag a video or GIF onto `Drop video here.bat`.
2. Quit Discord completely (tray icon > Quit Discord) and open it again.
3. Go to your profile, open the Clips widget and press the add button. The new clip is in the list.

The clip has no visible title and is tagged with a game called Exit, which has no icon on Discord. Discord does not offer clips without a game, so a small "Exit" caption may remain. Don't clear the title field in the widget, or the game name becomes large.

Videos up to two minutes are used whole. For longer ones the tool asks which part to cut. GIFs are looped. The widget plays clips without sound, on mouse hover.

## A Discord clip is missing from the widget

This happens when you recorded the whole screen instead of a game window, so the file has no game tag. Drag the clip from your `Discord Clips` folder onto the same `.bat` file to add one. The video itself stays the same.

## Other files

`Choose game and title.bat` asks which game and title to use.

`Restore original tags.bat` undoes tag changes on clips recorded by Discord. The old tags are kept next to your clips folder, in `Discord Clips - tag backup`. Quit Discord before running it.

## How it works

Discord stores a small block of data at the end of every clip: date, participants, title and game ID. The widget only lists clips that have a game ID. This tool writes that block into the file. It does not modify Discord, log in to your account or send anything over the network.

## Before you use it

This is an unofficial project with no connection to Discord. Discord may block this method or remove a clip, and nobody can guarantee how it treats accounts that use it. Other people can see the clips in your widget, so use your own videos and check that they don't show private chats or someone else's face.
