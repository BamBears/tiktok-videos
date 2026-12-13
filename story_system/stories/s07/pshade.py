import sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, '/home/claude/stories/kit')
from shader import shade


def one(i):
    n = 'f_%04d.png' % i
    shade(Image.open('frames_raw/' + n)).save('frames/' + n, compress_level=1)


if __name__ == '__main__':
    with Pool(2) as p:
        p.map(one, range(1, 1606), chunksize=8)
    print('shaded')
