# Long-form kit (16:9 Bible explainers)

Line-drawn HTML/SVG scenes rendered with Playwright + headless Chrome at 1920x1080, 24 fps.

- `lbase.py` style library (palette, figure(), props, cards, camera/animation JS)
- `timing.py` word-level timing from PROJ/words_picture.json
- `render.py` `PROJ=... SCENES=x_scenes python3 render.py sb|anim WI NW [scenes]`
- `mix.py` `PROJ=... MUSIC=Name python3 mix.py` (narration straight through, ducked music, optional PROJ/sfx.py, then the tag)
- `assemble.py` copies the Sabbath Meditation tag frames after tag_at
- `projects/` scene files and narration for past videos

The tag (frames + audio) is not stored here: extract it from videos/The_Bread_John_6_Long.mp4 starting at 267.375 s
(355 frames, 14.82 s) into kit/tag/frames and kit/tag/tag_audio.wav.

Encode: `ffmpeg -framerate 24 -i frames/%06d.jpg -i final_audio.wav -vf format=yuv420p -c:v libx264 -preset veryfast -crf 23 -tune animation -c:a aac -b:a 192k -movflags +faststart -shortest out.mp4`
