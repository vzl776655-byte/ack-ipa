"""生成 ACK 的启动音（MC 世界载入感）：四音上行 + 风噪 + 短混响。
输出 www/boot.wav（44.1kHz / 16bit / 单声道）。
"""
import wave, math, struct, os, random

SR = 44100
DUR = 1.7
N = int(SR * DUR)
buf = [0.0] * N


def tri(f, start, length, amp):
    s0 = int(start * SR)
    n = int(length * SR)
    for i in range(n):
        t = i / SR
        ph = (f * t) % 1.0
        v = 4 * abs(ph - 0.5) - 1.0
        atk = min(1.0, i / (0.006 * SR))
        env = atk * math.exp(-3.0 * t / length)
        idx = s0 + i
        if 0 <= idx < N:
            buf[idx] += v * env * amp


notes = [523.25, 659.25, 783.99, 1046.5]
for k, f in enumerate(notes):
    tri(f, k * 0.085, 0.95, 0.24)
    tri(f * 2.0, k * 0.085, 0.45, 0.045)

random.seed(7)
nn = int(0.32 * SR)
for i in range(nn):
    env = math.exp(-6.0 * i / nn)
    buf[i] += (random.random() * 2 - 1) * 0.035 * env

for d, g in ((0.055, 0.20), (0.110, 0.11), (0.190, 0.055)):
    off = int(d * SR)
    for i in range(N - off):
        buf[i + off] += buf[i] * g

peak = max(abs(x) for x in buf) or 1.0
scale = 0.72 / peak

frames = bytearray()
for x in buf:
    v = max(-1.0, min(1.0, x * scale))
    frames += struct.pack('<h', int(v * 32767))

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'www', 'boot.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(bytes(frames))

print('wrote', out, os.path.getsize(out), 'bytes')
