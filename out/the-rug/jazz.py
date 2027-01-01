"""The jazz of THE RUG (../good-cop/eps/jz.py): NXV_BAND=… python3 jazz.py FOLDER.  A lullaby for a thing that lies all day: the slowest bass in town; the lawyer comes in on tiptoe; and when she falls there is no music at all, only the hat has a drum roll"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../good-cop/eps'); from jz import *
# 3 · bad cop. He is asleep: the band plays low
kit(3., 4, .9); hit(3., (('stab', 'D5'), ('stab', 'A5'), ('bonest', 'D3'), ('sax', 'F4')), 1., .12); hit(3. + q + sw, (('stab', 'G#5'), ('bonest', 'B2'), ('sax', 'F4')), .9, .09); keys(3., 'F3 A3 B3 E4', .12, .8); walk(3., 'D2 - A1 - C2 - G1 - D2 - A1 -', .55); [drum(4. + i * .5, HF, .42, .7) for i in range(4)]; [drum(4. + i * .25, RD, .18, .45, d=.5, rel=.2) for i in range(8)]; stop(5.98, 'G#1')
# 6.5 · he says he was lying
kit(6.5, 10, 1.05, fill=True); walk(6.5, 'D2 E2 F2 F#2 G2 A2 Bb2 B2 C3 A2'); lick('sax', 6.5, f'-/{T2} A3/{T1} D4/{T2}! F4/{T1} A4/{T2} G#4/{T1} G4/{T2} F4/{T1} D4/1*!', .9); keys(6.5, 'F3 A3 C4 E4', .12, .8); hit(8., (('stab', 'C#5'), ('sax', 'E4'), ('bonest', 'Bb3')), .95, .10); keys(8., 'E3 G3 C#4 F4', .10, .7); lick('honk', 8.25, 'F3/1* D3/1* -/1', .8)
# 9 · the case
kit(9., 15, .8); walk(9., 'D2 C2 Bb1 A1 D2 E2 F2 A2 D2 C2 Bb1 A1 G1 A1 D2'); hit(9., (('bonest', 'D3'), ('bonest', 'Bb3'), ('sax', 'E4')), .9, .10); keys(9., 'G3 C#4 F4 Bb4', .10, .7); hit(10.5, (('bonest', 'D2'), ('bonest', 'G#2'), ('honk', 'D3')), .8, .25, fall=2); keys(11.25 + sw, 'F3 A3 B3 E4', .09, .4); drum(12.75, SN, .4, .6); stop(13.0, 'D2', 1.1)
# 17.5 · he wants his lawyer
kit(17.5, 6, 1., fill=True); walk(17.5, 'D2 F2 A2 C3 B2 A2'); hit(17.5, (('stab', 'D5'), ('stab', 'A5'), ('bonest', 'D3'), ('sax', 'F4')), 1., .12); hit(17.5 + q + sw, (('stab', 'F5'), ('bonest', 'C3'), ('sax', 'A4')), .9, .09); keys(17.5, 'F3 A3 C4 E4', .12, .8)
# 19 · he comes in on tiptoe; she looks at him for a long time
[part('honk').note(19. + i * q, N(n), .07, .6) for i, n in enumerate(('D3', 'F3', 'A3', 'G#3'))]; part('bass').note(19., N('D2'), .5, .6); [drum(19. + i * .25, HF, .35, .6) for i in range(4)]; stop(20.0, 'G#1', .6); [drum(20. + i * .25, RD, .12, .4, d=.5, rel=.2) for i in range(2)]
hit(20.94, (('bonest', 'D3'), ('honk', 'D3')), .8, .10); drum(20.94, KICK, .7); walk(21., 'D2 C2 Bb1 A1 G1 G#1 A1', .6); [drum(21. + i * .25, RD, .30, .55, d=.6, rel=.2) for i in range(7)]; stop(22.75, 'D2', .8)
# 26.5 · she looks down: a low string, and a drum roll that somebody else ends
part('bass').note(26.5, N('G#1'), .9, .7); [drum(26.55 + i * .0625, SN, .05 + .34 * (i / 23) ** 1.4, .5) for i in range(23)]
# 28.5 · nothing. Then the hat
[drum(29.50 + i * .05, SN, .10 + .05 * i, .4) for i in range(7)]; drum(29.87, KICK, .8); drum(29.87, SP, .7, .8, d=.6, rel=.3); part('honk').note(30.2, N('D3'), .12, .6)
# 32 · this is called a rug pull
good_night(32.); last(32.5); part('bass').note(33., N('A1'), .4, .6)
# 33.5 · from the floor
part('bass').note(33.5, N('D2'), .5, .55); [drum(33.5 + i * .5, HF, .35, .7) for i in range(3)]; keys(33.5, 'F3 A3 B3 E4', .10, .4); stop(35.2, 'D2', .7)
# 35.5 · always check what's under you
kit(35.5, 4, .9); walk(35.5, 'D2 E2 F2 A2'); keys(35.5, 'F3 A3 C4 E4', .12, .7); hit(36.5, (('open', 'A5'), ('stab', 'E5'), ('sax', 'B4'), ('bonest', 'F3'), ('bonest', 'D3')), 1., .24); part('bass').note(36.5, N('D2'), .7, .9); keys(36.5, 'F3 C4 E4 A4', .6, .9); drum(36.5, KICK, .8); drum(36.5, CR, .8, .8, d=.9, rel=.5); part('honk').note(37.25, N('A3'), .09, .7); part('honk').note(37.5, N('D3'), .12, .8); drum(37.5, KICK, .5)
done(sys.argv[1], 38.)
