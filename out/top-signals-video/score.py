#!/usr/bin/env python3
"""python3 score.py → audio/mix.wav (48 kHz, −14 LUFS). The kit (drums, plucks, piano through FluidSynth, room, level) is the one of out/scan-day-video/score.py; the notes are in arrange.py."""
import os
HERE_ = os.path.dirname(os.path.abspath(__file__)); src = open(HERE_ + '/../scan-day-video/score.py').read(); __file__ = HERE_ + '/score.py'; exec(compile(src, 'kit', 'exec'))
