"""Sound + original score for episode 13 (Hiroo Onoda). All synthesized; reuses the ep07 synth functions."""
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
    march = filt(sum(saw(f, d) for f, d in [(55, 0), (55, 0.004), (82.41, -0.003), (110, 0.002)]), 'low', 500)
    tense = filt(sum(saw(f, d) for f, d in [(110, 0.002), (116.54, -0.002), (164.81, 0.003)]), 'low', 950)
    hope = filt(sum(saw(f, d) for f, d in [(130.81, 0.002), (164.81, -0.002), (196, 0.003), (261.63, -0.001)]), 'low', 1300)

    def env(p):
        xs, ys = zip(*p)
        return np.interp(t, xs, ys)
    D, S, E = wt('dark'), wt('traveler'), wt('cows', 1)
    mus = norm(march) * env([(0, 0.9), (D - 1, 0.8), (D, 0.3), (S - 1, 0.4), (S, 0.2), (DUR, 0.2)]) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 2)) \
        + norm(tense) * env([(0, 0.5), (D - 1, 0.3), (D, 1.0), (S - 1, 1.0), (S, 0), (DUR, 0)]) \
        + norm(hope) * env([(0, 0), (S - 1, 0), (S, 0.7), (E - 1, 0.8), (E, 1.0), (DUR, 0.9)])
    drums = np.zeros(N); k = 0; tb = 0.3
    while tb < TM['duration'] - 1:
        x = hit(0.5) * (0.95 if k % 4 == 0 else (0.7 if k % 2 == 0 else 0.4))
        i = int(tb * SR); drums[i:i + len(x)] += x[:N - i]
        tb += 0.55; k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.4


def bell(f=392):
    t = tt(2.5)
    x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * d) for r, a, d in [(1, 1, 1.3), (2.0, 0.5, 1.8), (2.4, 0.3, 2.4), (3.0, 0.2, 3.0)])
    return norm(x * np.minimum(1, t / 0.004))


def tick():
    t = tt(0.08)
    return norm(filt(rng.standard_normal(len(t)), 'band', [2000, 6000], 2) * np.exp(-t * 90))


def main():
    sys.path.insert(0, HERE); sys.path.insert(0, '/home/claude/ep')
    import ep13
    sfx = Bus(); A = sfx.add
    for i, c in enumerate([s[0] for s in ep13.SCENES[1:]]):
        A(whoosh(0.4, i % 2 == 0), c - 0.12, 0.18, (-1) ** i * 0.3)
    A(hit(1.0), 0.05, 0.5); A(boom(1.6, 0.4), wt('World'), 0.3)
    for i in range(12):
        A(tick(), wt('29') + 0.07 * i, 0.3)
    A(hit(0.8), wt('years'), 0.35); A(bell(392), wt('Hiroo'), 0.2); A(bell(523), wt('Lubang'), 0.25); A(hit(0.7), wt('never'), 0.35)
    A(boom(2.0, 0.5), wt('took') - 0.05, 0.5); A(squeak(), wt('ran'), 0.2); A(plop(), wt('bananas'), 0.4); A(plop(), wt('bananas') + 0.3, 0.3)
    A(boom(0.6, 0.2), wt('cows') - 0.06, 0.45); A(thud(), wt('cows') + 0.2, 0.5)
    A(wind(2.0, 0.6), wt('leaflets'), 0.25); A(hit(0.9), wt('trick'), 0.4); A(wind(1.5, 0.5), wt('letters'), 0.2); A(thud(), wt('fake'), 0.4)
    A(bell(98), wt('dark'), 0.35); A(bell(155), wt('local'), 0.3); A(plop(), wt('walked'), 0.25)
    for w, extra in (('shot', 0), ('shot', 1)):
        A(boom(0.8, 0.3), wt(w, extra) - 0.02, 0.5); A(thud(), wt(w, extra) + 0.4, 0.45)
    A(hit(0.9), wt('dead', 1), 0.4); A(crackle(2.0, 40), wt('still'), 0.2); A(bell(196), wt('alone'), 0.3); A(wind(2.0, 0.8), wt('alone') - 0.5, 0.25)
    A(squeak(), wt('panda'), 0.2); A(boom(1.0, 0.3), wt('abominable'), 0.3); A(bell(660), wt('found', 1), 0.25); A(hit(0.8), wt('quit'), 0.3)
    A(plop(), wt('books'), 0.3); A(whoosh(1.2), wt('flew'), 0.35); A(bell(330), wt('1974'), 0.3); A(bell(523), wt('sword'), 0.25)
    A(hit(0.6), wt('rifle', 1), 0.3)
    for i in range(10):
        A(tick(), wt('500') + 0.08 * i, 0.35)
    A(bell(262), wt('dagger'), 0.25); A(hit(0.9), wt('pardoned'), 0.4); A(bell(523), wt('pardoned') + 0.1, 0.3)
    A(squeak(), wt('stolen'), 0.15); A(bell(392), wt('Brazil'), 0.3); A(hit(1.0), wt('farmer'), 0.45); A(bell(196), wt('farmer') + 0.1, 0.3)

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
