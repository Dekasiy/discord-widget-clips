Download `DiscordWidgetClips.exe` below and run it. You don't need to install anything else.

Your Discord account needs to have the Clips widget. Some users don't have it, and this tool can't turn it on.

1. Drop a video or GIF into the window and press Make clip.
2. Quit Discord from the tray icon and open it again.
3. Add the clip to the Clips widget on your profile.

The file is not code-signed, so Windows may say it protected your PC. Click More info, then Run anyway. If you would rather not run an exe, the same tool works as a script: see the README.

GitHub built this file from the source code in this repository. It includes FFmpeg (GPL v3), listed in `THIRD-PARTY.txt`.

New in 1.0.2:

- Closing the window during a conversion stops it and cleans up temporary files.
- Undo tag changes keeps edits you made to the clip in Discord afterwards.
- Music files with cover art are no longer treated as videos.
- FFmpeg can only open local files, so a disguised file can't make it connect to the internet.
