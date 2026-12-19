# Discord Widget Clips

Put your own video or GIF in the Clips widget on your Discord profile. Discord itself only offers clips it recorded in a game.

![A looping GIF playing in the Clips widget of a Discord profile](docs/demo.gif)

Works on Windows with the regular Discord app. You don't need Vencord, BetterDiscord or any other client mod.

## Download

Get `DiscordWidgetClips.exe` from the [latest release](https://github.com/Dekasiy/discord-widget-clips/releases/latest). It is a single file with nothing to install.

The exe is not code-signed, so Windows may say it protected your PC. Click More info, then Run anyway. GitHub builds the file from the code in this repository, and you can read the [build log](https://github.com/Dekasiy/discord-widget-clips/actions).

## Make a clip

1. Check that Discord has a Settings > Clips page. The app finds your clips folder or asks for it once.
2. Drop a video or GIF into the window and press Make clip.
3. Quit Discord completely (tray icon > Quit Discord) and open it again.
4. Go to your profile, open the Clips widget and press the add button. The new clip is in the list.

By default the clip has no visible title and is tagged with a game called Exit, which has no icon on Discord. Discord does not offer clips without a game, so a small "Exit" caption may remain. Don't clear the title field in the widget, or the game name becomes large. You can pick another game or type a title before making the clip.

A clip can be up to two minutes long. For a longer video, set where it should start. GIFs are looped. The widget plays clips without sound.

## A Discord clip is missing from the widget

This happens when you recorded the whole screen instead of a game window, so the file has no game tag. Drop the clip from your `Discord Clips` folder into the app to add one. The video itself stays the same.

Undo tag changes puts the old tags back. They are kept next to your clips folder, in `Discord Clips - tag backup`. Quit Discord before using it.

## Run it as a script

Download the code with the green Code button, then install Python and ffmpeg:

```powershell
winget install Python.Python.3.12
```

```powershell
winget install Gyan.FFmpeg
```

Drag a video onto `Drop video here.bat`. `Choose game and title.bat` asks for the game and title, and `Restore original tags.bat` undoes tag changes. `python app.py` opens the window.

## How it works

Discord stores a small block of data at the end of every clip: date, participants, title and game ID. The widget only lists clips that have a game ID. This tool writes that block into the file, along with your Discord user ID, which it reads from clips you already have. It does not modify Discord, log in to your account or send anything over the network.

## Before you use it

This is an unofficial project with no connection to Discord. Discord may block this method or remove a clip, and nobody can guarantee how it treats accounts that use it. Other people can see the clips in your widget, so use your own videos and check that they don't show private chats or someone else's face.

The exe includes FFmpeg and other programs listed in [THIRD-PARTY.txt](THIRD-PARTY.txt).
