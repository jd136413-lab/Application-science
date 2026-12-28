#!/bin/bash
# halo lumineux et couleurs un peu plus vives sur les images 3D
ffmpeg -v error -y -framerate 60 -start_number $1 -i /tmp/fusee/n/%04d.jpg -frames:v $2 -filter_complex "[0]scale=1920:1080:flags=lanczos,format=gbrp,split[a][b];[b]lutrgb=r='max(0,val-150)*2.2':g='max(0,val-160)*2':b='max(0,val-170)*2',scale=480:270,gblur=12,scale=1920:1080[c];[a][c]blend=all_mode=screen:all_opacity=.75,eq=contrast=1.06:saturation=1.22" -q:v 2 -start_number $1 /tmp/film/g/fu/%04d.jpg
