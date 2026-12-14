"""Sound + original score for episode 11 (Lake Nyos). All synthesized; reuses the ep07 synth functions."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
EP07 = os.environ.get('EP07_MIX', '/home/claude/tiktok-videos/stickman_system/episodes/ep07/audio_mix.py')
# load ep07's synth helpers (everything before main), pointed at this episode's timings
src = open(EP07).read().split('# ------------------------------------------------------------------ build the mix')[0]
src = src.replace('/home/claude/ep07/', HERE + '/').split('    B = wt(\'explodes\')')[0].split('# ------------------------------------------------------------------ original score')[0]
exec(src)
from scipy import signal


def score():
    t = np.arange(N) / SR

    def saw(f, det=0.0):
        return 2 * ((t * f * (1 + det)) % 1.0) - 1
    dark = filt(sum(saw(f, d) for f, d in [(55, 0), (55, 0.004), (65.41, -0.003), (82.41, 0.002)]), 'low', 450)
    tense = filt(sum(saw(f, d) for f, d in [(110, 0.002), (116.54, -0.002), (164.81, 0.003)]), 'low', 950)
    hope = filt(sum(saw(f, d) for f, d in [(130.81, 0.002), (164.81, -0.002), (196, 0.003), (261.63, -0.001)]), 'low', 1300)

    def env(p):
        xs, ys = zip(*p)
        return np.interp(t, xs, ys)
    B, A_, S, K = wt('exploded'), wt('killed', 1), wt('scientists'), wt('another')
    mus = norm(dark) * env([(0, 0.9), (B, 1.0), (S, 0.5), (K, 1.0), (DUR, 0.5)]) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 5)) \
        + norm(tense) * env([(0, 0.6), (8, 0.3), (B - 8, 0.6), (B, 1.0), (A_, 0.7), (S - 1, 0), (K - 0.5, 0), (K + 1, 1.0), (DUR, 0.6)]) \
        + norm(hope) * env([(0, 0), (S - 1, 0), (S, 0.8), (K - 1, 0.8), (K, 0), (DUR, 0)])
    drums = np.zeros(N); k = 0; tb = 0.3
    while tb < TM['duration'] - 1:
        x = hit(0.5) * (0.95 if k % 4 == 0 else (0.7 if k % 2 == 0 else 0.4))
        i = int(tb * SR); drums[i:i + len(x)] += x[:N - i]
        tb += 0.6; k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.4


def bell(f=392):
    t = tt(2.5)
    x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * d) for r, a, d in [(1, 1, 1.3), (2.0, 0.5, 1.8), (2.4, 0.3, 2.4), (3.0, 0.2, 3.0)])
    return norm(x * np.minimum(1, t / 0.004))


def tick():
    t = tt(0.08)
    return norm(filt(rng.standard_normal(len(t)), 'band', [2000, 6000], 2) * np.exp(-t * 90))


def clang(f=900):
    t = tt(0.6)
    x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * d) for r, a, d in [(1, 1, 9), (2.76, 0.6, 12), (5.4, 0.4, 16)])
    return norm(x + filt(rng.standard_normal(len(t)), 'high', 2500) * np.exp(-t * 60) * 0.8)


def main():
    sys.path.insert(0, HERE); sys.path.insert(0, '/home/claude/ep')
    import ep11
    sfx = Bus(); A = sfx.add
    for i, c in enumerate([s[0] for s in ep11.SCENES[1:]]):
        A(whoosh(0.4, i % 2 == 0), c - 0.12, 0.18, (-1) ** i * 0.3)
    A(hit(1.0), 0.05, 0.5); A(bell(130), wt('killed'), 0.35); A(boom(1.6, 0.4), wt('1,746'), 0.35); A(plop(), wt('drowned'), 0.4)
    A(bell(523), wt('Nyos'), 0.2); A(squeak(), wt('peaceful'), 0.12); A(wind(2.0, 0.5), wt('volcano'), 0.2)
    for i in range(10):
        A(plop(), wt('gas') + 0.23 * i, 0.16, (-1) ** i * 0.4)
    A(thud(), wt('weight'), 0.45); A(thud(), wt('trapped'), 0.45); A(squeak(), wt('soda'), 0.2); A(hit(0.8), wt('21st'), 0.35)
    for i in range(8):
        A(tick(), wt('around') + 0.14 * i, 0.3)
    A(crackle(1.0, 60), wt('something'), 0.3); A(boom(2.0, 0.4), wt('landslide'), 0.4); A(crunch(), wt('landslide'), 0.35)
    A(boom(2.2, 0.3), wt('rumble'), 0.35); A(wind(2.0, 1.0), wt('voices'), 0.35)
    A(boom(3.2, 1.0), wt('exploded') - 0.2, 0.7); A(wind(3.0, 1.0), wt('cloud'), 0.4); A(hit(0.9), wt('carbon'), 0.35)
    A(wind(3.0, 0.6), wt('mist'), 0.25); A(thud(), wt('heavier'), 0.45); A(wind(2.5, 1.0), wt('downhill'), 0.35)
    A(siren(1.4), wt('fast'), 0.08); A(whoosh(1.0), wt('car'), 0.35); A(wind(1.4, 0.8), wt('shoved'), 0.3)
    A(thud(), wt('dropped') + 0.2, 0.55); A(thud(), wt('dropped') + 0.35, 0.4); A(bell(98), wt('fifteen'), 0.35); A(hit(0.9), wt('3,500'), 0.35)
    A(bell(330), wt('woke'), 0.2); A(bell(155), wt('dead'), 0.3); A(bell(196), wt('flies', 1), 0.3); A(thud(), wt('dead', 1), 0.4)
    A(boom(1.4, 0.3), wt('rusty'), 0.3); A(bell(523), wt('scientists'), 0.25); A(hit(0.8), wt('straw'), 0.35); A(plop(), wt('straw') + 0.3, 0.45)
    A(wind(2.4, 1.0), wt('shoots'), 0.3); A(whoosh(1.2), wt('fountain'), 0.35)
    for i in range(7):
        A(plop(), wt('lets') + 0.2 * i, 0.18)
    A(boom(2.0, 0.5), wt('Kivu'), 0.45); A(hit(0.9), wt('bigger'), 0.35); A(boom(2.4, 0.5), wt('million'), 0.4); A(hit(1.0), ep11.TEND, 0.5); A(bell(98), ep11.TEND + 0.1, 0.35)

    ir_t = tt(0.9)
    ir = filt(rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6), 'low', 4000); ir /= np.sqrt(np.sum(ir ** 2))
    fx = sfx.b + 0.22 * np.stack([signal.fftconvolve(sfx.b[:, c], ir)[:N] for c in (0, 1)], 1)
    nar, nsr = sf.read(os.path.join(HERE, 'narration.wav'))
    nar = signal.resample_poly(nar, SR // nsr, 1)
    voice = np.zeros(N); voice[:len(nar)] = nar[:N]
    e = signal.sosfiltfilt(signal.butter(2, 6, 'low', fs=SR, output='sos'), np.abs(voice))
    e = np.clip(e / (np.max(e) * 0.25), 0, 1)
    mus = score()
    mix = np.stack([voice, voice], 1) + np.stack([mus, mus], 1) * 0.13 * (1 - 0.55 * e)[:, None] + fx * 0.55 * (1 - 0.35 * e)[:, None]
    mix *= np.clip((DUR - np.arange(N) / SR) / 0.6, 0, 1)[:, None]
    mix = mix[:int(DUR * SR)]
    sf.write(os.path.join(HERE, 'mix_raw.wav'), mix / np.max(np.abs(mix)) * 0.95, SR, subtype='PCM_24')
    print('mix written', len(mix) / SR, 's')


main()
