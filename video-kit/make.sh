set -e
cd /home/claude/rt
(node render.js 0 1 2 7 > r1.log 2>&1 &) ; (node render.js 3 5 > r2.log 2>&1 &) ; node render.js 4 6 > r3.log 2>&1
while [ $(ls out/s_*.mp4 2>/dev/null | wc -l) -lt 8 ]; do sleep 5; done; sleep 3
bash assemble.sh narration.mp3 main.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 main.mp4)
ffmpeg -y -loglevel error -i main.mp4 -i "/mnt/user-data/uploads/Sabbath Video Music/Explorer.wav" -filter_complex "[1:a]atrim=0:$D,asetpts=PTS-STARTPTS,volume=0.42,afade=t=in:d=1.5,afade=t=out:st=$(python3 -c "print($D-2.5)"):d=2.5,aformat=sample_rates=44100:channel_layouts=stereo[m];[0:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit[n1][n2];[m][n1]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=600[md];[n2][md]amix=inputs=2:normalize=0:duration=first[a]" -map 0:v -map "[a]" -map_chapters -1 -map_metadata -1 -c:v copy -c:a aac -b:a 192k main_music.mp4
W=/home/claude/sabbath-videos/videos/While_He_Waited_s.mp4; WD=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $W)
ffmpeg -y -loglevel error -ss $(python3 -c "print($WD-13.5)") -i $W -t 4.1 -c:v libx264 -c:a aac share.mp4
F="scale=1080:1920,setsar=1,fps=30"; A="aformat=sample_rates=44100:channel_layouts=stereo"
C=$(python3 -c "print(round($D-0.1,3))")
ffmpeg -y -loglevel error -i main_music.mp4 -i share.mp4 -i tag/Sabbath_Meditation_tag_vertical_calm.mp4 -filter_complex "[0:v]trim=0:$C,setpts=PTS-STARTPTS,$F[v0];[0:a]atrim=0:$C,asetpts=PTS-STARTPTS,$A[a0];[1:v]$F[v1];[1:a]$A[a1];[2:v]$F[v2];[2:a]$A[a2];[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" -map_chapters -1 -map_metadata -1 -c:v libx264 -b:v 2600k -maxrate 3000k -bufsize 5200k -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Her_Chance_Chanced_s.mp4
ffmpeg -y -loglevel error -i main_music.mp4 -i tag/story_endcard.mp4 -filter_complex "[0:v]trim=0:53.5,setpts=PTS-STARTPTS,fade=t=out:st=52.7:d=0.8,$F[v0];[0:a]atrim=0:53.5,asetpts=PTS-STARTPTS,afade=t=out:st=52.7:d=0.8,$A[a0];[1:v]$F[v1];[1:a]$A[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -map_chapters -1 -map_metadata -1 -c:v libx264 -b:v 2600k -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Her_Chance_Chanced_Story.mp4
for f in Her_Chance_Chanced_s.mp4 Her_Chance_Chanced_Story.mp4; do echo $f $(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 $f | tr '\n' ' ') $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); done
echo FINISHED
