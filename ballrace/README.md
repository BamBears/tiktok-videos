# Ball race generator
Daily job: `python3 daily.py YYYY-MM-DD` renders 3 comeback ball races (1080x1920, 60 fps)
to /mnt/user-data/outputs and writes manifest.json (file, caption, dueAt).
Build first: `gcc -O3 -march=native -ffast-math -w -o sim sim.c -lm && gcc -O3 -march=native -ffast-math -shared -fPIC -o splat.so splat.c && pip install cairocffi --break-system-packages && mkdir -p out chk`
