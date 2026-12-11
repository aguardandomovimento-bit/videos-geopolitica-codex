from pathlib import Path
import sys, subprocess, os
# uso: python postprocess_intro_codex.py <real> <entrada> <topo> <base> <fundo_2a4> <cutout> <saida> [duracao_preview]
real,src,top,bottom,single,cut,out=sys.argv[1:8]
limit=float(sys.argv[8]) if len(sys.argv)>8 else 62.6
w=Path('extrair/_trabalho')/f'janela_real{real}'
filter_graph=(
"[0:v][1:v]overlay=x=0:y=0:enable='lt(t,4)':shortest=0[bg];"
"[2:v]scale=980:-2,crop=980:674:0:130,setsar=1,trim=duration=2,setpts=PTS-STARTPTS[top];"
"[3:v]scale=980:-2,crop=980:674:0:0,setsar=1,trim=duration=2,setpts=PTS-STARTPTS[bottom];"
"color=c=0xff1e5a:s=980x32:r=30:d=2[line];"
"[top][line][bottom]vstack=inputs=3[split];"
"[4:v]scale=980:-2,crop=980:1380:0:150,setsar=1,trim=duration=2,setpts=PTS-STARTPTS+2/TB[single];"
"[bg][split]overlay=x=50:y=170:enable='lt(t,2)':shortest=0[a];"
"[a][single]overlay=x=50:y=170:enable='between(t,2,4)':shortest=0[b];"
"[6:v]scale=-2:1450[gc];"
"[b][gc]overlay=x='-700+900*(t-2)':y=300:enable='between(t,2,4)':shortest=0[c];"
"[c][5:v]overlay=x=0:y=0:enable='lt(t,0.6)':shortest=0[d];"
"[d]ass="+str((w/'leg.ass').as_posix())+"[out]"
)
filter_graph=filter_graph.replace('crop=980:674:0:130',f"crop=980:674:0:{os.environ.get('INTRO_TOP_Y','130')}")
filter_graph=filter_graph.replace('crop=980:674:0:0',f"crop=980:674:0:{os.environ.get('INTRO_BOTTOM_Y','0')}")
filter_graph=filter_graph.replace('crop=980:1380:0:150',f"crop=980:1380:0:{os.environ.get('INTRO_SINGLE_Y','150')}")
filter_graph=filter_graph.replace('scale=-2:1450[gc]',f"scale=-2:{os.environ.get('INTRO_CUTOUT_H','1450')}[gc]")
cmd=['ffmpeg','-y','-v','error','-i',src,'-loop','1','-i',str(w/'bg.png'),'-stream_loop','-1','-i',top,'-stream_loop','-1','-i',bottom,'-stream_loop','-1','-i',single,'-loop','1','-i',str(w/'capa.png'),'-loop','1','-i',cut,'-filter_complex',filter_graph,'-map','[out]','-map','0:a','-t',str(limit),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
