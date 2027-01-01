"""The jazz of TOO EARLY (../good-cop/eps/jz.py): NXV_BAND=… python3 jazz.py FOLDER.  The joke of the music is the one of the film: the band comes in a little before it should, and where the toaster answers, everybody stops"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../good-cop/eps'); from jz import *
# 4.5 · bad cop: two punches, the bass walks round the chair; the toast: silence
kit(4.5, 4); walk(4.5, 'D2 F2 A2 C3'); hit(4.5, (('stab', 'D5'), ('stab', 'A5'), ('bonest', 'D3'), ('sax', 'F4')), 1., .12); hit(4.5 + q + sw, (('stab', 'G#5'), ('bonest', 'B2'), ('sax', 'F4')), .9, .09); keys(4.5, 'F3 A3 B3 E4', .12, .8); stop(5.5)
walk(6.0, 'D2 - A1 - D2', .6); [drum(6. + i * .5, HF, .45, .7) for i in range(3)]; stop(7.25, 'G#1')
# 8 · he is a trading bot. Fast, and always before the beat
kit(8., 8, 1.05, fill=True); walk(8., 'D2 E2 F2 F#2 G2 A2 Bb2 B2'); R = f'-/{T2} A4/{T1} D5/{T2}! F5/{T1} A5/{T1}* A5/{T1}* A5/{T1}! G5/{T2} F5/{T1} D5/1*!'; lick('stab', 8., R, .9); lick('sax', 8., R.replace('5/', '4/').replace('A4/' + T1 + ' D4', 'A3/' + T1 + ' D4', 1), .85); keys(8., 'F3 A3 C4 E4', .12, .8); hit(9. - sw / 2, (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'Bb3')), .9, .08); keys(9., 'E3 G3 C#4 F4', .10, .7); lick('honk', 9., f'D3/1* -/1 D3/1*', .8); hit(9.75 - sw / 2, (('stab', 'D5'), ('sax', 'F4'), ('bonest', 'A3')), .95, .09)
# 10 · the case. Long steps; after the word sold, a low brass
kit(10., 14, .8); walk(10., 'D2 C2 Bb1 A1 D2 E2 F2 A2 D2 C2 Bb1 A1 G1 A1'); hit(10., (('bonest', 'D3'), ('bonest', 'Bb3'), ('sax', 'E4')), .9, .10); keys(10., 'G3 C#4 F4 Bb4', .10, .7); hit(11.75, (('bonest', 'D2'), ('bonest', 'G#2'), ('honk', 'D3')), .9, .34, fall=3); keys(12.25 + sw, 'F3 A3 B3 E4', .09, .4); drum(13.5, SN, .4, .6); stop(14., 'D2', 1.1); part('honk').note(14.52, N('D3'), .10, .7); part('honk').note(14.72, N('C#3'), .16, .7)
# 18 · so she tried saying nothing: the bass alone, on his toes
walk(18., 'D2 - A1 - D2 -', .7); [drum(18. + i * q, RD, .30, .6, d=.6, rel=.2) for i in range(6)]; drum(18., KICK, .5); part('saxv').line([(18., N('A4'), .34, 0), (18.34, N('G#4'), .24, .4), (18.58, N('F4'), .50, .8)], .9, vib=45, vr=6, scoop=1.2, fall=3., breath=0, rel=.08)
# 19.5 · a foot on the hi-hat. It is the only thing that moves
[drum(19.5 + i * .5, HF, .40 + .05 * i, .8) for i in range(9)]; [drum(21.5 + i * .25, RD, .16 + .03 * i, .5, d=.5, rel=.2) for i in range(4)]; part('bass').note(20.5, N('A1'), .5, .45); part('bass').note(21.5, N('G#1'), .5, .5); [drum(22.75 + i * .0625, SN, .05 + .30 * (i / 20) ** 1.3, .5) for i in range(20)]; stop(24., 'D2', .9)
# 27.5 · that was the confession
part('bass').note(27.5, N('D2'), .5, .7); drum(27.5, KICK, .6); drum(27.5, CR, .3, .4, d=.5, rel=.3); keys(27.5, 'F3 A3 B3 E4', .10, .6); walk(28., 'C2 Bb1 A1 G#1 G1', .5); [drum(28. + i * .25, RD, .25, .5, d=.6, rel=.2) for i in range(6)]; drum(29.1, ED, .5, .6)
# 31.5 · case dismissed
good_night(31.5); last(32.); part('bass').note(32.5, N('D2'), .4, .7); keys(32.5, 'F3 A3 C4 E4', .3, .6); part('honk').note(32.75, N('A3'), .09, .7); part('honk').note(33., N('D3'), .12, .8); drum(33., KICK, .5)
done(sys.argv[1], 34.)
