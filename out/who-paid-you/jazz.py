"""The jazz of WHO PAID YOU? (../good-cop/eps/jz.py): NXV_BAND=… python3 jazz.py FOLDER.  Everything is said twice: the trumpet asks, and the tenor says the same thing back, a little worse. In the second hour it is the other way round"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../good-cop/eps'); from jz import *
# 5 · bad cop
kit(5., 4); walk(5., 'D2 F2 A2 C3'); hit(5., (('stab', 'D5'), ('stab', 'A5'), ('bonest', 'D3'), ('sax', 'F4')), 1., .12); hit(5. + q + sw, (('stab', 'G#5'), ('bonest', 'B2'), ('sax', 'F4')), .9, .09); keys(5., 'F3 A3 B3 E4', .12, .8)
# the sentence he does not repeat: the bass alone, and it waits for him
walk(6., 'D2 - A1 - C2 - B1 -', .55); [drum(6. + i * .5, HF, .40, .7) for i in range(4)]; [drum(6. + i * .25, RD, .18, .45, d=.5, rel=.2) for i in range(7)]; stop(7.75, 'G#1', .9); part('honk').note(8.36, N('C#3'), .10, .5); part('bass').note(8.75, N('A1'), .2, .5)
# who paid you? who paid you? the same three notes
lick('stab', 9.72, f'D5/1/3* F5/1/3* G#5/1/3*!', .55); walk(9., 'D2 C2 Bb1', .55); [drum(9. + i * .25, RD, .22, .5, d=.5, rel=.2) for i in range(3)]; lick('honk', 10.66, f'D3/1/3* F3/1/3* G#3/1/3*!', .7); walk(11., 'D2 E2 F2 G2 A2', .6); [drum(11. + i * .25, RD, .28, .5, d=.5, rel=.2) for i in range(5)]; lick('honk', 13.24, f'D3/1/3* G#3/1/3*!', .7); stop(13.26, 'D2', .9)
# 13.5 · hour two: he asks the questions
kit(13.5, 8, 1.05, fill=True); walk(13.5, 'D2 E2 F2 F#2 G2 A2 Bb2 B2'); lick('stab', 13.5, f'A4/{T2} D5/{T1} F5/{T2}! D5/{T1}', .9); lick('sax', 14., f'A3/{T2} D4/{T1} F4/{T2}! D4/{T1}', .9); keys(13.5, 'F3 A3 C4 E4', .12, .8); hit(14.5, (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'Bb3')), .95, .10); keys(14.5, 'E3 G3 C#4 F4', .10, .7); lick('honk', 15., f'D3/{T2}* F3/{T1}* G#3/1*', .8)
# 15.5 · the lamp is on her. A clock
part('bass').note(15.5, N('D2'), .8, .8); drum(15.5, KICK, .7); hit(15.5, (('bonest', 'D2'), ('bonest', 'G#2')), .8, .30, fall=2); [drum(15.75 + i * .5, ED, .16, .35) for i in range(6)]; [drum(15.5 + i * .5, HF, .34, .6) for i in range(7)]; part('bass').note(17.25, N('G#1'), .5, .55); stop(18.5, 'D2', .9)
# 25 · that's not a confession, twice
walk(25., 'D2 - A1 - D2 C2 Bb1 A1', .55); [drum(25. + i * .5, HF, .40, .7) for i in range(5)]; [drum(25. + i * .25, RD, .18, .45, d=.5, rel=.2) for i in range(9)]; lick('honk', 27.68, f'D3/1/3* G#3/1/3*!', .7); stop(27.72, 'D2', .8)
# 33.5 · follow the crumbs: down the stairs, one at a time
keys(33.5, 'F3 A3 B3 E4', .12, .6); walk(33.5, 'D2 C2 B1 Bb1 A1 G#1 G1 F#1 F1 E1', .62); [drum(33.5 + i * .25, RD, .26, .5, d=.6, rel=.2) for i in range(10)]; [drum(33.75 + i * .5, HF, .4, .7) for i in range(5)]; hit(35.5, (('bonest', 'D3'), ('bonest', 'Bb3'), ('sax', 'E4')), .9, .22, fall=2); stop(36.25, 'D2', .8)
# 36.5 · one cracker per opinion
good_night(36.5); last(37.); part('bass').note(37.5, N('A1'), .3, .6)
# 39 · and a full stop
hit(39.25, (('honk', 'D3'), ('bonest', 'D2')), .9, .14); drum(39.25, KICK, .6); part('bass').note(39.25, N('D2'), .4, .8)
done(sys.argv[1], 40.)
