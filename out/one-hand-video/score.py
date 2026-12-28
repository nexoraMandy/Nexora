#!/usr/bin/env python3
"""The music of ONE HAND: original, calm, 60 BPM (b = half a second), piano, strings and a low sine, no drums. The crowd comes in one note at a time, one note is left
when the robot asks, the lines pull everything up to it, and the hand is a single low breath.   python3 score.py -> audio/mix.wav (48 kHz, -16 LUFS). Same kit as out/top10-video/score.py."""
import os
ME = os.path.dirname(os.path.abspath(__file__)); K = open(ME + '/../top10-video/score.py').read(); a, z = K.index('# 0 Mandy'), K.index('piano = play(')
__file__ = ME + '/score.py'; os.makedirs(ME + '/audio', exist_ok=True); exec(K[:a])
# 0 it flies · 5.8 the wallets · 14.4 the question
motif(.6, .8, 0, 60, 4); strings(0, 'D', 6, 36); low(0, 38, 6, .20); note(.6, 50, 6, 46)
arp(6, 'G', 4, 44, 2.); strings(6, 'G', 4, 40); low(6, 43, 4, .26); arp(10, 'D', 4, 46, 2.); strings(10, 'D', 4.4, 42); low(10, 38, 4.4, .28)
for i in range(16): note(6 + i * .46, (74, 78, 81, 86, 83, 90, 78, 93)[i % 8] + (0 if i < 8 else 2 if i % 3 == 0 else 0), 1.5, 26 + i)
note(14.5, 66, 6, 50); note(16.1, 74, 5, 54); note(16.1, 62, 5, 40); note(18.4, 69, 4, 40)
# 20.8 the lines, all to one place · 30.4 one wallet
for b, n, d, v in ((20.8, 'Bm', 3.2, 46), (24, 'G', 3.2, 50), (27.2, 'A', 3.2, 54)): arp(b, n, d, v, 3.); strings(b, n, d, v); low(b, CH[n][0], d, .32)
for i in range(18): note(21 + i * .5, 62 + (0, 4, 7, 9, 12, 16, 12, 9, 14)[i % 9] + i // 6 * 2, 1.6, 34 + i)
strings(30.4, 'Bm', 5.6, 50); low(30.4, 35, 5.6, .40); note(30.4, 47, 6, 58); note(30.5, 78, 5, 54); note(33, 74, 4, 48)
# 36.2 one hand · 41.4 rejected · 45.2 NEXORA
t = T(3.2); put(fx, 36.6 * B, np.sin(2 * np.pi * (44 * t + 5 * (1 - np.exp(-t / .12)))) * np.exp(-t / .8) * np.minimum(1, t / .02), .5)
note(37.3, 59, 5, 52); note(38.5, 66, 4, 56); note(38.5, 47, 5, 48); note(41.6, 43, 5, 56); note(41.6, 55, 4, 46); note(41.6, 62, 4, 48); low(41.4, 43, 3.8, .26)
strings(45, 'D', 5, 40); low(45, 38, 5, .24); motif(45.2, .55, 0, 58, 4)
exec(K[z:])
