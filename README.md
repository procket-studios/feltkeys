<p align="center"><img src="docs/banner.png" alt="Feltkeys: learn real piano pieces on your own piano. It listens, waits and corrects you." width="100%"></p>

<p align="center"><a href="../../releases/latest"><img src="docs/download.png" alt="Download for Android" width="330"></a></p>

<p align="center"><b>799 pieces and lessons</b> &nbsp;·&nbsp; <b>Works with any piano</b> &nbsp;·&nbsp; <b>Listens on your phone, not in the cloud</b></p>

<br>

<table>
<tr>
<td width="25%"><img src="docs/home.png" alt="The first page, with a piece to carry on with and first lessons"></td>
<td width="25%"><img src="docs/library.png" alt="The library, with search, levels and composers"></td>
<td width="25%"><img src="docs/piece.png" alt="A piece, with a choice of hands and of Learn, Perform or Preview"></td>
<td width="25%"><img src="docs/play.png" alt="Notes falling onto a piano keyboard"></td>
</tr>
<tr>
<td align="center"><b>Pick up where you left off</b></td>
<td align="center"><b>Find your next piece</b></td>
<td align="center"><b>Choose how to practise</b></td>
<td align="center"><b>Follow the falling notes</b></td>
</tr>
</table>

## Three ways to play

- **Learn** waits for each note and corrects you.
- **Perform** follows your tempo, loudness and pedalling, then gives you a score.
- **Preview** plays the piece on a concert grand, or on your own digital piano.

## Made for real practice

- **Hears your piano** through the microphone, or connects to a digital piano by USB.
- **One hand at a time.** Practise the right hand, the left, both, or just the tune.
- **Slow it down and loop it.** Repeat any bars at 25% to 120% speed.
- **Bring your own music.** Open any MIDI file and play it the same way.
- **Day and night looks**, upright or sideways.

<p align="center"><img src="docs/landscape.png" alt="The keyboard filling the screen with the phone sideways" width="100%"></p>

## Install

1. On your Android phone (Android 8 or newer), open the [latest release](../../releases/latest) and download the `.apk` file.
2. Open the file and let Android install it. New versions install over the old one and keep your scores and settings.

## Updates

<img src="docs/update.png" alt="An Update button on the first page" width="230" align="right">

From version 2.7, Feltkeys looks for new versions when it opens and shows an **Update** button. This repository is private, so the app needs a read-only key:

1. On GitHub, [make a fine-grained token](https://github.com/settings/personal-access-tokens/new).
2. Under **Repository access**, choose **Only select repositories** and pick this one.
3. Under **Permissions**, add **Contents** with **Read-only** access. Give it nothing else.
4. In Feltkeys, tap the download arrow on the first page and paste the key.

The key stays on the phone and is left out of Android's backups. Before opening an update, the app checks that it was signed with the same key as the installed version.

When the token expires, make a new one and paste it in the same place.

<br clear="right">

## Build it

```bash
bash feltkeys-android/build.sh   # makes feltkeys-android/Feltkeys.apk
bash tests/updater.sh            # checks the updater
```

This needs a JDK and the Android SDK; the copies inside Unity's Android module work. The signing key and the music data are not in this repository, so a fresh copy will not build without them.

| Folder | What is in it |
|---|---|
| `feltkeys/` | The app itself: one page and the model that hears notes |
| `feltkeys-android/` | The Android wrapper, the updater and the build script |
| `tests/` | Checks |

## Credits

All compositions are in the public domain. Scores come from the [MuseTrainer library](https://github.com/musetrainer/library), Craig Stuart Sapp's [Humdrum editions](https://github.com/craigsapp) and the [ASAP dataset](https://github.com/fosfrancesco/asap-dataset) (the last two CC BY-NC-SA 4.0), and [Bernd Krueger](http://www.piano-midi.de) (CC BY-SA), all adapted. Carmen (typeset by Alex O’S) and The Blue Danube (N. Kouremenos) come from the [Mutopia Project](https://www.mutopiaproject.org) ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), adapted), and the other orchestra tunes from its public-domain scores. Carol of the Bells was arranged for this app, its TikTok version with ChatGPT. Note listening was trained on [MAESTRO](https://magenta.tensorflow.org/datasets/maestro) (CC BY-NC-SA 4.0). Piano sound: [Salamander Grand Piano](https://github.com/Tonejs/audio/tree/master/salamander) by Alexander Holm (CC BY 3.0), shortened. Not for commercial use.
