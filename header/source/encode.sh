FF="./ffmpeg.exe -hide_banner -loglevel error -y"; RAW="-f rawvideo -pix_fmt rgb24 -s 1280x512 -r 24 -i film.raw"
( $FF $RAW -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -movflags +faststart site/film.mp4 ) &
( $FF $RAW -vf "fps=15,scale=800:320:flags=lanczos" -c:v libwebp_anim -g 1 -q:v 55 -compression_level 4 -loop 0 w.webp ) &
( $FF $RAW -c:v libaom-av1 -crf 33 -b:v 0 -cpu-used 6 -row-mt 1 -tiles 2x1 -pix_fmt yuv420p -loop 0 -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 -vf "scale=out_color_matrix=bt709:out_range=tv" av.avif ) &
wait
python - <<'P'
import numpy as np;from PIL import Image
f=np.load('film.npy',mmap_mode='r');Image.fromarray(f[17*24]).save('name.png');Image.fromarray(f[int(9.2*24)]).save('peak.png')
P
ls -la site w.webp av.avif
