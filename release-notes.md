Download `DiscordWidgetClips.exe` below and run it. You don't need to install anything else.

Your Discord account needs to have the Clips widget. Some users don't have it, and this tool can't turn it on.

1. Drop a video or GIF into the window and press Make clip.
2. Quit Discord from the tray icon and open it again.
3. Add the clip to the Clips widget on your profile.

The file is not code-signed, so Windows may say it protected your PC. Click More info, then Run anyway. If you would rather not run an exe, the same tool works as a script: see the README.

GitHub built this file from the source code in this repository. It includes FFmpeg (GPL v3), listed in `THIRD-PARTY.txt`.

New in 1.0.4:

- The window shows where clips are saved, and you can change the folder. A missing folder is no longer replaced with the default one.
- Converting uses about half of the processor and runs at low priority, so games stay smooth. It takes longer than before.
- Undo tag changes works after an interrupted or failed write and for clips you moved, skips damaged backups, handles clips with the same name in different folders and keeps a title you changed later in Discord.
- Unfinished files no longer stay in the clips folder when the disk is full or you close the window.
- Playlists disguised as videos can't open web addresses or network shares.
- The game list is refreshed from Discord with every release. The app itself still works offline.
- Large GIFs no longer fill the disk with temporary files.
- Your user ID is found when the clips folder has square brackets in its path.
