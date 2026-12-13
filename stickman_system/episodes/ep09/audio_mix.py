"""Sound + original score for episode 9 (Hannibal). All synthesized; reuses the ep07 synth functions."""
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
    dark = filt(sum(saw(f, d) for f, d in [(55, 0), (55, 0.004), (65.41, -0.003), (110, 0.002)]), 'low', 480)
    tense = filt(sum(saw(f, d) for f, d in [(110, 0.002), (130.81, -0.002), (164.81, 0.003)]), 'low', 900)
    hope = filt(sum(saw(f, d) for f, d in [(130.81, 0.002), (164.81, -0.002), (196, 0.003), (261.63, -0.001)]), 'low', 1400)

    def env(p):
        xs, ys = zip(*p)
        return np.interp(t, xs, ys)
    A_, R, Z = wt('Alps'), wt('reaches'), wt('wipes', 1)
    mus = norm(dark) * env([(0, 0.8), (A_, 1.0), (R - 1, 0.8), (R, 0.2), (DUR, 0.4)]) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 5)) \
        + norm(tense) * env([(0, 0.6), (15, 0.5), (A_, 1.0), (R - 0.5, 1.0), (R, 0), (Z - 2, 0.9), (DUR, 0)]) \
        + norm(hope) * env([(0, 0), (R - 0.3, 0), (R + 0.3, 1.0), (R + 8, 0.6), (DUR, 0.5)])
    drums = np.zeros(N); k = 0; tb = 0.3
    while tb < TM['duration'] - 1:
        x = hit(0.5) * (0.95 if k % 4 == 0 else (0.7 if k % 2 == 0 else 0.45))
        i = int(tb * SR); drums[i:i + len(x)] += x[:N - i]
        tb += 0.6; k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.45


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
    import ep09
    sfx = Bus(); A = sfx.add
    for i, c in enumerate([s[0] for s in ep09.SCENES[1:]]):
        A(whoosh(0.4, i % 2 == 0), c - 0.12, 0.18, (-1) ** i * 0.3)
    A(hit(1.0), 0.05, 0.5); A(siren(1.2), wt('elephants'), 0.07); A(boom(1.4, 0.5), wt('mountains'), 0.3)
    A(thud(), wt('worse'), 0.5); A(hit(0.8), wt('218'), 0.4); A(bell(196), wt('Hannibal'), 0.3); A(whoosh(1.0), wt('Rome'), 0.3)
    for i in range(6):
        A(thud(), wt('marches') + 0.25 * i, 0.2)
    for i in range(12):
        A(tick(), wt('37') + 0.07 * i, 0.3)
    A(boom(1.2, 0.3), wt('river'), 0.2)
    for i in range(5):
        A(clang(500), wt('build') + 0.28 * i, 0.15)
    A(plop(), wt('think'), 0.3); A(crunch(), wt('panic'), 0.3); A(plop(), wt('jump') + 0.4, 0.5); A(plop(), wt('drown'), 0.4)
    A(plop(), wt('drown') + 0.3, 0.35); A(bell(660), wt('snorkels'), 0.2); A(hit(0.9), wt('Alps'), 0.4); A(bell(147), wt('waiting'), 0.25)
    for i in range(4):
        A(boom(1.0, 0.7), wt('rocks') + 0.28 * i, 0.3, (-1) ** i * 0.5)
    A(crunch(), wt('army'), 0.35); A(whistle(1.0), wt('flying') - 0.3, 0.2); A(whistle(0.8), wt('over', 1), 0.15)
    for i in range(8):
        A(tick(), ep09.ls(7) + 0.14 * i, 0.3)
    A(wind(3.5, 1.0), wt('top') - 0.2, 0.4); A(bell(392), wt('Italy'), 0.25); A(bell(523), wt('Italy') + 0.15, 0.25)
    A(hit(0.7), wt('worse', 1), 0.35); A(crackle(0.8, 30), wt('ice') - 0.2, 0.2); A(whistle(1.4), wt('slide') - 0.2, 0.2)
    A(boom(2.4, 1.0), wt('landslide'), 0.55); A(crunch(), wt('landslide') + 0.3, 0.5)
    for i in range(4):
        A(clang(420), wt('build', 1) + 0.3 * i, 0.15)
    A(crackle(2.6, 60), wt('fire') - 0.8, 0.35); A(plop(), wt('poured'), 0.25); A(crunch(), wt('crack'), 0.7); A(hit(0.8), wt('crack'), 0.35)
    A(bell(262), wt('fifteen'), 0.3); A(thud(), wt('26,000'), 0.5); A(boom(1.6, 0.8), wt('crushes'), 0.5)
    for i in range(5):
        A(clang(700 + 60 * i), wt('crushes') + 0.18 * i, 0.15, (-1) ** i * 0.6)
    A(wind(3.0, 0.9), wt('cold') - 0.3, 0.4); A(bell(131), wt('one'), 0.35); A(plop(), wt('swamp'), 0.3); A(hit(1.0), wt('eye') - 0.1, 0.45)
    A(bell(98), wt('Two'), 0.3)
    for i in range(14):
        A(tick(), wt('about', 1) + 0.09 * i, 0.3)
    A(boom(2.2, 1.0), wt('single'), 0.5); A(hit(0.9), ep09.TEND, 0.45)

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
