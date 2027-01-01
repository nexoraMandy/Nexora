#!/bin/bash
# the sounds of the site itself, played by its own code at their own volume → audio/sfx/NAME.f32 (stereo, 48 kHz)
cd "$(dirname "$0")/../dev-wallet-video" && node render_sfx.js tick blip swell chime rise swoosh token wallet err rev pulse && mkdir -p ../what-went-up/audio && rm -rf ../what-went-up/audio/sfx && mv audio/sfx ../what-went-up/audio/sfx && rmdir audio
