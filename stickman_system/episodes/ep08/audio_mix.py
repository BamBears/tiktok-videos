"""Sound + original score for episode 8 (Siege of Leningrad). All synthesized; reuses the ep07 synth functions."""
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
    O, E = wt('orchestra'), wt('siege')
    mus = norm(dark) * env([(0, 0.8), (O - 1, 0.9), (O, 0.2), (E, 0.2), (DUR, 0)]) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 6)) \
        + norm(tense) * env([(0, 0.4), (23, 0.7), (41, 1.0), (O - 1, 0.6), (O, 0), (DUR, 0)]) \
        + norm(hope) * env([(0, 0), (O - 0.3, 0), (O + 0.3, 1.0), (E + 6, 0.9), (DUR, 0.2)])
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
    import ep08
    sfx = Bus(); A = sfx.add
    for i, c in enumerate([s[0] for s in ep08.SCENES[1:]]):
        A(whoosh(0.4, i % 2 == 0), c - 0.12, 0.18, (-1) ** i * 0.3)
    A(hit(1.0), 0.05, 0.5); A(plop(), wt('glue'), 0.3); A(crackle(3.0, 40), 0.2, 0.15)
    A(hit(0.8), wt('1941'), 0.35); A(thud(), wt('trapped'), 0.5); A(hit(0.6), wt('two'), 0.3)
    A(hit(0.9), wt('surrender'), 0.3); A(boom(1.6, 0.8), wt('wiped'), 0.5)
    A(crackle(2.0, 30), wt('sits') - 0.5, 0.2)
    A(whistle(0.9), wt('drops') - 0.3, 0.2)
    for i in range(3):
        A(boom(1.5, 0.9), wt('bombs') - 0.15 + 0.18 * i, 0.3)
    A(bell(98), wt('starve'), 0.35); A(wind(3.0, 0.6), wt('november') - 0.2, 0.15)
    for i in range(10):
        A(tick(), wt('125') + 0.07 * i, 0.35)
    for i in range(3):
        A(thud(), wt('few') - 0.2 + 0.18 * i, 0.25)
    A(hit(0.7), wt('half'), 0.35); A(thud(), wt('wood'), 0.4)
    A(wind(5.5, 1.0), wt('winter') - 0.2, 0.35); A(bell(1200), wt('forty'), 0.12)
    A(crackle(3.5, 55), wt('burn') - 0.2, 0.3); A(clang(350), wt('furniture') + 0.4, 0.2)
    A(plop(), wt('leather') + 0.45, 0.4); A(bell(131), wt('thousands'), 0.35)
    A(siren(2.0), wt('darker') - 0.3, 0.08); A(clang(240), wt('arrested') - 0.1, 0.5); A(thud(), wt('arrested') - 0.1, 0.6)
    A(bell(523), wt('tanya'), 0.2); A(bell(440), wt('only') - 0.05, 0.25); A(bell(349), wt('tanya', 1), 0.25); A(bell(294), wt('left'), 0.3)
    A(wind(5.0, 0.8), wt('lifeline') - 0.3, 0.25); A(whoosh(1.2), wt('race'), 0.35)
    A(whistle(0.8), wt('attack') - 0.8, 0.18); A(boom(2.0, 1.0), wt('attack') - 0.1, 0.55); A(crunch(), wt('attack') + 0.1, 0.6)
    A(thud(), wt('rather'), 0.35)
    O = wt('orchestra')
    for i, f in enumerate((262, 262, 330, 392, 330, 392, 440, 523, 494, 392, 440, 523)):
        A(bell(f), O - 0.3 + 0.32 * i, 0.12)
    for i in range(16):
        A(tick(), wt('872') + 0.055 * i, 0.25)
    A(hit(1.0), wt('1944'), 0.4)
    for i in range(5):
        A(boom(1.2, 0.4), wt('1944') - 0.3 + 0.27 * i, 0.2, (-1) ** i * 0.6)
    A(bell(98), wt('800,000'), 0.4)
    for i, f in enumerate((523, 659, 784, 1047)):
        A(bell(f), wt('saint') + 0.14 * i, 0.2)
    A(hit(0.8), ep08.TEND, 0.4)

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
