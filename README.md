# The Rashtrakutas

**The Empire That Challenged North and South India**  
A vertical history documentary following the Rashtrakutas from Dantidurga’s rise to the fall of Manyakheta and the dynasty’s cultural legacy.

[![Govinda III and the Rashtrakutas](thumbnails/Rashtrakutas_YouTube_Thumbnail.jpg)](thumbnails/Rashtrakutas_YouTube_Thumbnail.jpg)

[Shorts cover](thumbnails/Rashtrakutas_Shorts_Cover.jpg) · [Frame gallery](qa/Review.jpg) · [English subtitles](subtitles/Rashtrakutas.srt) · [Historical notes](HISTORICAL_DOSSIER.md)

## The 60 fps cut

The 178.8-second film combines 23 original paintings and 16 animated maps. It preserves the original edited voice track and 99 subtitle cues. The [scene sheet](edit/Scene-timing.csv) uses 60 fps, starting at frame zero and excluding the out-frame. The renderer samples the 30 Hz editorial timeline twice per interval.

| Time | Sequence |
| --- | --- |
| 0:04 | Dantidurga’s rise and the change of power at Badami |
| 0:47 | Pala backing for Chakrayudha and Pratihara control at Kannauj |
| 1:08 | Govinda III’s northern and southern campaigns |
| 1:45 | Inland trade and the western ports |
| 2:06 | Indra III’s advance and temporary capture of Kannauj |
| 2:15 | Takkolam and the advance towards Kanchi |
| 2:38 | The sack of Manyakheta and the Western Chalukya takeover |

The boundaries and routes are schematic. Hatching distinguishes campaign reach and temporary occupation from the Deccan core. The flags are graphic markers. The paintings and Govinda III cover portraits are artistic reconstructions.

## Build the film

The repository contains the editable production sources, both QGIS projects, 18 prepared map plates, source audio and the mastered mix. Rendered movies, intermediate clips and caches are excluded.

Use Windows, Python 3.13, FFmpeg and FFprobe on PATH. Install Open Sans Bold as `fonts/OpenSans-Bold.ttf` to match the captions, or use the renderer’s Windows fallback. Map labels also use Palatino Linotype, Georgia and Segoe UI. Run the commands below from the repository root.

```powershell
python -m pip install -r requirements.txt
python restore.py
python production/cut.py
python production/render.py render
python production/audit_maps.py
python production/film.py
python production/check_export.py
```

The restore script assembles the large original files under `geo/` and `audio/` from verified parts. It preserves existing edits. Rendering uses NVIDIA NVENC by default. For CPU rendering, set `$env:ATLAS_CPU = "1"` in PowerShell before running the render commands.

The output is `../Rashtrakutas_Recut.mp4`. Move any existing copy out of the way before rendering. The [export checks](qa/Export.json) and [frame cadence](qa/Cadence.json) describe the approved 1080 × 1920 version.

## Editing

- Adjust timing in [cut.py](production/cut.py), territorial changes in [frontier.py](production/frontier.py) and typography in [film.py](production/film.py).
- After restoring the sources, open [Rashtrakutas.qgz](geo/Rashtrakutas.qgz) or [Takkolam.qgz](geo/Takkolam.qgz) with QGIS 3.44 LTR. Run `production/atlas.py --export` using QGIS Python with Shapely to refresh plates after map edits. Running the script without flags rebuilds the projects from the data definitions.
- [Music and effects](edit/Audio-cues.csv) use the original Tripartite project recordings, remixed under the narration. Run the following to regenerate the stems, mix and cue sheets before rendering.

```powershell
python production/mix.py
ffmpeg -y -i audio/Mix.wav -af volume=-1.5dB -ar 44100 -c:a aac -b:a 256k audio/Master.m4a
python production/cues.py
```

For the source recording and timing decisions see the [narration edit report](AUDIO_TIMING_REPORT.md). Geographic layers use Natural Earth coastlines and rivers. The [dossier](HISTORICAL_DOSSIER.md) uses the original map sequence IDs. Additional background on the struggle for Kannauj is available from [Tripura University](https://tripurauniv.ac.in/site/images/pdf/StudyMaterialsDetail/BA-1ST%28History%29-History%20of%20India%20up%20to%201206%20AD.pdf#page=134) and [INFLIBNET](https://ebooks.inflibnet.ac.in/icp01/chapter/major-dynasties-of-north-india-647-1200-ce/).
