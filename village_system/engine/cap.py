import sys, base64, subprocess, threading, os, time, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

PORT = int(os.environ.get('PORT', '8765'))


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.dirname(os.path.abspath(__file__)))
    h.log_message = lambda *a: None
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('127.0.0.1', PORT), h) as s:
        s.serve_forever()


threading.Thread(target=serve, daemon=True).start()
time.sleep(0.5)

mode = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                          args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
                                '--enable-webgl', '--no-sandbox'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    logs = []
    pg.on('console', lambda m: logs.append(m.text))
    pg.on('pageerror', lambda e: logs.append('ERR ' + str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/' + os.environ.get('PAGE', 'index.html'))
    try:
        pg.wait_for_function('window.READY === true', timeout=180000)
    except Exception as e:
        print('\n'.join(logs)); raise
    if mode == 'still':
        for s in sys.argv[2:]:
            f = int(float(s) * 30)
            t0 = time.time()
            url = pg.evaluate(f'window.renderFrame({f})')
            open(f'st_{s}.jpg', 'wb').write(base64.b64decode(url.split(',', 1)[1]))
            print(s, 'took %.2fs' % (time.time() - t0))
    else:
        f0, f1, outp = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        tmp = outp[:-4] + '.part.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg',
                               '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                               '-r', '30', tmp], stdin=subprocess.PIPE)
        t0 = time.time()
        for f in range(f0, f1):
            url = pg.evaluate(f'window.renderFrame({f})')
            ff.stdin.write(base64.b64decode(url.split(',', 1)[1]))
            if f % 60 == 0:
                print(outp, f, '%.1fs' % (time.time() - t0), flush=True)
        ff.stdin.close()
        if ff.wait() == 0:
            os.replace(tmp, outp)
    if logs:
        print('\n'.join(logs[-10:]))
    b.close()
