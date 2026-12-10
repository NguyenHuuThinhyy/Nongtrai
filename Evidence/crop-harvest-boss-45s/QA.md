# Village-to-boss story revision

45 seconds, 1920x1080. 23 contiguous source windows: 25.3 seconds of village imagery and 19.7 seconds of boss imagery. Village activities include planting, harvesting, animal care, fishing and the restaurant. Story: fresh start, daily village life, mist and danger, defense of home, return to the village. Main combat plays at 1.86x; narration and subtitles retain their own timing.

One male English Edge TTS recording, 113 words, 43.78494 seconds, starts at 0.6 seconds and ends at 44.38494. Long pauses were shortened; silence detection at -38 dB for 0.5 seconds finds no long silent runs. Vietnamese captions follow remapped word timing. One narration clip, without gaps between separate voice clips.

Original 166 BPM score with a restrained village opening, ominous transition and fuller combat rhythm. Music carve strength 0.45, music gain 0.65. Nineteen impact accents are mapped through source offsets and playback rate. Sword combos, dodge poses, golem windup/slam, ice shards and shockwave in capture v3 are staged trailer actions, not newly released gameplay abilities. Village footage comes from the earlier live capture; boss footage is capture v3.

Final CHECK.json: passed, zero lint/runtime/layout errors, zero runtime/layout warnings, 8/8 contrast checks. One advisory lint warning remains about five timed elements sharing an effects track. Camera overscan is intentional and reported only as layout information. Inspected snapshots at 2, 6, 14, 18.3 and 42 seconds: clear village crop activity, restaurant, misty ruins transition and closing title. Vietnamese font glyphs and caption safe zones are intact. Canonical media grading lowers village warmth and saturation while retaining readable gameplay.

Preview: http://localhost:3003/#project/crop-harvest-boss-45s
Delivery MP4 pending preview approval; the existing original farm MP4 is preserved.
Optional animation-map reinspection did not complete in the local headless renderer and was stopped. Primary runtime/layout/contrast checks and current snapshots completed successfully; the old animation-map file is not evidence for this recut.
Faster voice revision: 137 words in 43.785 seconds, 187.74 words/minute versus 154.85 previously (21.2% faster). Guy male English voice regenerated at +35% rate and neutral pitch, phrase timing aligned to the existing village/boss scene cues. Long pauses removed; final silence check at -38dB/0.5s finds none. Vietnamese captions rewritten to match. Source: media/village-story-fast-en.wav.
CHECK-fast-voice.json passed after voice/caption changes, with zero runtime or layout errors.

Female narration revision: one English Aria recording, 143 words, 43.785 seconds (195.96 words/minute), start 0.6s. Clause timing retains scene alignment. Silence check at -38dB/0.5s finds no long gaps. Vietnamese caption text matches the new personal story. User explicitly approved export to D:/Unity3D.
Female delivery completed: D:/Unity3D/CropHarvest_Village_Boss_45s_EN_Female_VI.mp4, 89,245,166 bytes, 45.000 seconds, H.264 1920x1080 24fps with AAC audio. Full FFmpeg decode passed; sampled export frames inspected. Stable render profile: one worker, low-memory screenshot mode, 300000ms player-ready timeout.
