"""What is heard besides her: the station CHILLHOP of the radio of the site at 90 to the minute, the band of the MANDY FILES when the lamp goes on, the sounds of the site. Seconds of the film."""
b = 2 / 3
CUTS = [7, 24, 26.5, 38.5, 45, 52, 61.5]; ASKS = [10, 15, 19, 30.5, 36, 41, 56, 65.5]; WHIPS = [19, 36, 50]
SFX = [(i * b, 'wallet', .9) for i in range(4)] + [(max(0, i * b - .06), 'swoosh', .8) for i in range(1, 4)] + [(4 * b - .1, 'swoosh', 1.3), (4 * b, 'swell', .7)] + [(n * b, 'tick', 2.2) for n in CUTS] + [(n * b - .06, 'swoosh', .8 if n not in WHIPS else 0.) for n in ASKS] + [(n * b, 'wallet', .85) for n in ASKS] + [(n * b - .22, 'swoosh', 2.6) for n in WHIPS]
SFX += [(7 * b - .12, 'swoosh', 1.1), (4.98, 'chime', .5), (21.96, 'swoosh', 1.5)] + [(22.22 + .075 * j, 'token', .55) for j in range(7)] + [(23.22, 'swoosh', 1.2), (26.98, 'chime', .8), (42.60, 'swell', 1.0), (42.62, 'rev', .5), (43.67, 'pulse', 1.), (69 * b, 'tick', 5.), (69 * b + .10, 'tick', 7.), (49.32, 'chime', .8), (75 * b - .17, 'tick', 7.)]
# where the music changes: (from, to, low-pass Hz, gain)
UNDER = [(0., 4 * b, 900, 1.0), (21.98, 23.3, 700, .9), (30.0, 31.3, 900, .9), (50 * b, 69 * b, 1100, .85)]; STOP = [(42.25, 42.62), (69 * b - .02, 75 * b + 9)]
ROOMS = dict(room=(15., .10, 5200), street=(38., .05, 7000), roof=(30., .03, 7000), night=(13., .13, 3600), files=(8., .16, 2600))       # the walls round her voice: how soon they are quiet, how much, how dull
WHERE = [(0, 'room'), (19 * b, 'street'), (36 * b, 'roof'), (50 * b, 'night'), (69 * b, 'files')]
