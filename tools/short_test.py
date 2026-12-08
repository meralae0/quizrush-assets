"""Shorts « défi » courts (1 question, ~15 s) pour tester le nouveau format.
Usage : python3 tools/short_test.py EP ID "HOOK" OUT.mp4"""
import sys, os, json, wave
sys.path.insert(0, os.path.dirname(__file__))
import build_ep as B
import render_quiz as R
from render_quiz import *
import numpy as np
from PIL import ImageDraw

LVL = {'EASY': 'EASY', 'MEDIUM': 'MEDIUM', 'HARD': 'HARD', 'GENIUS': 'GENIUS'}

MASCOT = False

def card(q, photo, state, hook, tiles=None):
    im = card_916(q, 1, 1, photo, state, hook, tiles); d = ImageDraw.Draw(im)
    # badge niveau à la place de « 1/1 »
    px0, py0 = 60, 385; f2 = mont(40); s = LVL.get(q.get('lvl', 'HARD'), 'HARD')
    d.rounded_rectangle([px0 + 22, py0 + 22, px0 + 160, py0 + 86], 22, fill=PINK)
    tw = d.textlength(s, font=f2); w = tw + 36
    d.rounded_rectangle([px0 + 22, py0 + 22, px0 + 22 + w, py0 + 86], 22, fill=PINK)
    d.text((px0 + 40, py0 + 30), s, font=f2, fill=WHITE)
    f = mont(46)
    t = 'COMMENT YOUR ANSWER! 👇' if state == 'q' else 'DID YOU GET IT? 👇'
    t = t.replace(' 👇', '')
    y = V_BAR_Y + 60
    x0 = 330 if MASCOT else 60
    if MASCOT: f = mont(40)
    d.rounded_rectangle([x0, y, VW - 60, y + 96], 30, fill=YEL)
    d.text(((x0 + VW - 60 - d.textlength(t, font=f)) / 2, y + (25 if MASCOT else 22)), t, font=f, fill=NAVY)
    return im

def endcard(path):
    im = bg(VW, VH); d = ImageDraw.Draw(im); f = mont(84)
    for j, (t, c) in enumerate([('NEW QUIZ', WHITE), ('EVERY DAY', YEL)]):
        d.text(((VW - d.textlength(t, font=f)) / 2, 640 + j * 110), t, font=f, fill=c)
    f2 = popb(54); t = 'Follow Quiz Rush Show'; d.text(((VW - d.textlength(t, font=f2)) / 2, 900), t, font=f2, fill=PINK)
    f3 = popb(46); t = 'Drop your score in the comments!'; d.text(((VW - d.textlength(t, font=f3)) / 2, 990), t, font=f3, fill=WHITE)
    im.save(path)

def composite(src, dst, voice, pre, TS, tend, total, FPS=30):
    import subprocess, math
    import mascot as M
    from PIL import Image
    n = int(round(total * FPS)); hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(voice[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(voice) else 0 for k in range(n)])
    ref = max(1e-6, np.percentile(rms[rms > 1e-4], 90) if (rms > 1e-4).any() else 1)
    W, H = VW, VH
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    k = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        t = k / FPS; fr_ = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
        mouth = min(1.0, rms[min(k, n - 1)] / ref) if k < n else 0
        blink = (t % 2.7) < 0.13
        if t >= tend:
            te = t - tend; sc = min(1.0, te / 0.25)
            sz = int(520 * (0.6 + 0.4 * sc)); sp = M.draw('wave', te, 0, blink, sz)
            fr_.alpha_composite(sp, (W // 2 - sz // 2, 360 - sz // 2 + int(math.sin(te * 4) * 6)))
        else:
            yo = int(math.sin(t * 4) * 4)
            if t < 0.45:
                e = t / 0.45; yo += int((1 - e) ** 2 * 320 - math.sin(e * math.pi) * 30); pose = 'point'
            elif t < pre: pose = 'point'
            elif t < pre + TS: pose = 'think'; mouth = 0
            elif t < pre + TS + 1.4:
                pose = 'joy'; yo -= int(abs(math.sin((t - pre - TS) * 6)) * 45); mouth = 0
            else: pose = 'idle'
            sp = M.draw(pose, t, mouth, blink and pose != 'joy', 320)
            fr_.alpha_composite(sp, (10, 1420 + yo))
        enc.stdin.write(fr_.convert('RGB').tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.wait()

def main(ep, i, hook, out):
    ep = f'episodes/{ep}'
    meta, qs, photo, b = B.load(ep)
    clips = B.voice_clips(ep) if hasattr(B, 'voice_clips') else voice_clips(ep)
    os.makedirs(f'{b}/t', exist_ok=True); bt = f'{b}/t'
    sfx = f'{b}/sfx'; make_sfx(sfx)
    tick = load_wav(f'{sfx}/tick.wav')[0]; ding = load_wav(f'{sfx}/ding.wav')[0]
    TS = 5; BAR = (60, V_BAR_Y, VW - 60, 22); TXT = (f'{V_CIRCLE[0]}-tw/2', f'{V_CIRCLE[1]}-th/2', 70)
    q = qs[i]; qv, av = clips[1 + 2 * i], clips[2 + 2 * i]
    pre = fr(len(qv) / SR + 0.3); ta = fr(max(2.5, len(av) / SR + 0.6))
    ps = []
    for j in range(TS + 1):
        pj = f'{bt}/q{i}_{j}.png'; card(q, photo[i], 'q', hook, B.reveal(meta, q, i, j * 2, 10)).save(pj); ps.append(pj)
    ap = f'{bt}/a{i}.png'; card(q, photo[i], 'a', hook).save(ap)
    segs = [f'{bt}/s{i}.mp4']; segment_puz(ps, ap, segs[0], pre, TS, ta, BAR, TXT)
    ev = [('voice', 0.1, qv)] + [('tick', pre + s, None) for s in range(TS)] + [('ding', pre + TS, None), ('voice', pre + TS + 0.3, av)]
    t = pre + TS + ta
    ec = f'{bt}/end.png'; endcard(ec); d = 2.0; still(ec, d, f'{bt}/end{i}.mp4'); segs.append(f'{bt}/end{i}.mp4'); t += d
    open(f'{bt}/l{i}.txt', 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{bt}/l{i}.txt', '-c', 'copy', f'{bt}/v{i}.mp4'])
    N = int(t * SR) + SR; voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
    for kind, at, data in ev:
        s = int(at * SR); src = data if kind == 'voice' else (tick * 0.7 if kind == 'tick' else ding * 0.8)
        tgt = voice if kind == 'voice' else fx; e = min(N, s + len(src)); tgt[s:e] += src[:e - s]
    make_music(f'{sfx}/music_t.wav', t + 1)
    mus = load_wav(f'{sfx}/music_t.wav')[0][:N]; mus = np.pad(mus, (0, N - len(mus)))
    env = np.convolve((np.abs(voice) > 0.01).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
    mix = voice + fx * 0.5 + mus * 0.8 * (1 - 0.6 * np.clip(env * 4, 0, 1)); mix = mix[:int(t * SR)]
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    if MASCOT:
        composite(f'{bt}/v{i}.mp4', f'{bt}/vm{i}.mp4', voice, pre, TS, pre + TS + ta, t)
        os.replace(f'{bt}/vm{i}.mp4', f'{bt}/v{i}.mp4')
    raw = f'{bt}/m{i}.wav'
    with wave.open(raw, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype(np.int16).tobytes())
    run(['ffmpeg', '-y', '-v', 'error', '-i', f'{bt}/v{i}.mp4', '-i', raw, '-map', '0:v', '-map', '1:a',
         '-af', 'loudnorm=I=-14:TP=-1.5,volume=2dB,alimiter=limit=0.89', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', out])
    print(out, round(t, 1))

if __name__ == '__main__':
    if '--mascot' in sys.argv: MASCOT = True; sys.argv.remove('--mascot')
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])
