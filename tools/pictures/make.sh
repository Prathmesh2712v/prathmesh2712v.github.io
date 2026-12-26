#!/bin/bash
# Rebuilds the project pictures from 3D scenes. Every screen, person and object in them is invented or modelled; there are no photos in the frame.
#
# usage: BLENDER=<blender 4.5> PLAYWRIGHT=<folder that contains node_modules/playwright-core> CHROME=<chrome or chromium> tools/pictures/make.sh [name…]
# names: erp kiosk panel llm vision truuna robot pos table mirror (all of them when left out)
#
# Needs python3 with Pillow. The first run downloads about 1.5 GB into tools/pictures/work (not part of the repository). One picture takes 5 to 15 minutes on a small laptop.
set -e
cd "$(dirname "$0")"; SRC=$PWD; export WORK=${WORK:-$SRC/work}; SITE=$(cd ../.. && pwd); mkdir -p "$WORK"/{tex,out}
NAMES=${*:-erp kiosk panel llm vision truuna robot pos table mirror}
render() { nice "$BLENDER" -b --factory-startup -P "$SRC/$1.py" ${2:+-- $2} | grep -E "Error|RENDERED" ; }
screen() { node "$SRC/shoot.mjs" "$SITE" "$SRC/screens.html" "$WORK/tex" "$@"; }                  # sample app screen as a picture
jpg() { python3 -c "import sys; from PIL import Image, ImageEnhance; ImageEnhance.Brightness(Image.open(sys.argv[1]).convert('RGB')).enhance(float(sys.argv[3])).save(sys.argv[2], quality=93)" "$WORK/out/$1.png" "$WORK/tex/$2.jpg" "${3:-1}"; }

[ -d "$WORK/assets/farm_soil" ] || python3 "$SRC/fetch.py" "$WORK/assets"
[ -d "$WORK/people/rb/poses" ] || python3 "$SRC/fetch_people.py" "$WORK/people/rb"
python3 "$SRC/make_tex.py" "$WORK/tex"

for n in $NAMES; do
  case $n in      # small pictures that appear on the screens come first
    kiosk) render scene_worker; jpg worker worker; screen kiosk@960x600 ;;
    vision) render scene_cctv; for i in 0 1 2 3 4 5; do jpg cam$i cam$i 1.12; done; screen vision@940x588 ;;
    pos) render scene_items; for i in milk milk2 paneer dahi ghee butter lassi shrikhand chaas; do jpg item_$i item_$i; done; screen pos@960x600 receipt@400x590 ;;
    table) render scene_cafe; render cafe_boxes; jpg cafe cafe 1.12; screen table@940x588 ;;
    robot) render scene_fieldcam; jpg fieldcam field 1.12; python3 "$SRC/overlay.py" "$WORK/out/fieldcam_index.png" "$WORK/tex/field_mask.png"; screen robot@940x588 ;;
    mirror) screen mirror@700x1000 ;;
    panel) screen panel@960x540 ;;
    erp | llm) screen $n@940x588 ;;
  esac
  render scene_$n; python3 "$SRC/finish.py" "$WORK/out" "$SITE/public/media/projects" $n
done
