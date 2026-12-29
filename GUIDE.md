# Setup guide (Windows)

From download to stream in about ten minutes. No Python and no installer needed.

## 1. Download and start

1. Open the **[latest release](../../releases/latest)** and download the zip that ends in **`DOWNLOAD-THIS.zip`**. It has everything, including the server that reads the race (`Server Files`).
2. Right click the zip, choose **Extract All...** and pick a folder, for example *Documents*. Do not start the program from inside the zip.
3. Double click **`UmaRaceOverlay.exe`**. If Windows says *Windows protected your PC*, press **More info** and then **Run anyway**: the program is not signed.
4. Choose what you want to show. You can change it at any time.

## 2. Try it without the game

On the Home page press **Play a demo race**. A made-up race runs from start to finish with every board you have switched on, exactly as it will look on stream. Nothing is saved or counted. Press the button again to stop it.

![Home page](.github/docs/settings-home.png)

## 3. Add it to OBS

The tower and every board are separate windows, so you can place each one where you like.

1. In OBS press **+** under *Sources* and choose **Window Capture**. Set *Capture Method* to **Windows 10 (1903 and up)**.
2. Pick the window **Umamusume Race Overlay (Windows)**. The Home page has a button that copies this name.
3. Add one more source for each board you use:

| Board | Window name |
| --- | --- |
| Results | Umamusume Race Results (Windows) |
| Standings | Umamusume Standings (Windows) |
| Skill luck | Umamusume Skill Luck (Windows) |
| Team match | Umamusume Match (Windows) |

A window that is hidden is not in OBS's list. Press **Show overlay window** on the Home page first, and open *Place the boards on screen* there for the boards. Drag each window where you want it, then press the same button again to hide it. Then press **Play a demo race** and check your scene.

**Black or solid background?** Start the program with `--chroma` (right click your shortcut, *Properties*, add ` --chroma` at the end of *Target*) and add a **Chroma Key** filter (green) to the source.

## 4. Race

1. In the game's graphics settings use *Windowed* or *Borderless windowed*.
2. Start **Uma Musume**. The overlay starts the server by itself, and the dot on the Home page turns **green** when it is ready.
3. Run a race. The tower slides in, and the boards follow after the finish.

## 5. Make it yours

- **What to show:** Home page, *Tower*, *Advanced* or *Tournament*, and *Setup* for ready-made choices.
- **Colours and design:** Look page. The preview next to it shows every change at once.
- **Pictures:** People page. Add one picture per player, or press **Import pictures zip...** if someone gave you a zip. The download has no uma pictures, because the art belongs to Cygames.

## 6. For tournaments (optional)

**Points:** the program counts them by itself. To read them from your own Google Sheet, open *Scoring System > Points*, choose **My Google Sheet** and follow the pictures.

**Fill in your sheet by itself:** open *Scoring System > Sheet filler*. This is for the owner of the sheet, and you do it once.

1. Press **Copy the script**. Your secret code is already in it.
2. In the Google Sheet open **Extensions > Apps Script**, delete what is there, paste the script and save.
3. Press **Deploy > New deployment**, choose the type **Web app**, set *Execute as* to **Me** and *Who has access* to **Anyone**, and press **Deploy**.
4. Paste the **Web app** link (it ends in `/exec`) into the program, choose the round and press **Test the link**.
5. Tick **Send every finished race by itself**. Without internet a race waits and is sent later.

It only fills *Placing* cells that are still empty. Keep the link and the code private.

**Team match:** Draft page. **Skills spreadsheet:** Data page.

## 7. Update

When a new version is out a window asks if you want it: press **Update now**. Settings and pictures stay.

## Something does not work

Open the **Help** page first. It checks the game, the server and the folders, and **Copy for support** copies everything somebody needs to help you.

| Problem | Try this |
| --- | --- |
| I do not see the overlay | It is hidden until a race starts. Press **Show overlay window** or **Play a demo race**. |
| It is hidden behind the game | Set the game to *Windowed* or *Borderless windowed*. |
| OBS cannot find a window | Show that window first (step 3), then open the list in OBS again. |
| The dot stays yellow | The game is not running yet. |
| The dot is red | The server does not answer. Look at the Help page, and check that the `Server Files` folder is next to `UmaRaceOverlay.exe`. |
| The program does not start | Paste `%APPDATA%\race-overlay-native\crash.log` into the address bar of the Explorer and add that file to an issue. |

Every option is explained in the [manual](MANUAL.md).
