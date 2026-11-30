# Draft comment: Hex's idle microphone keeps a multipoint headset in hands-free

**Status: posted by Austin, 2026-11-30**, as a comment on hex#788. Nothing more
is owed upstream for now: the issue is already `needs-design`, and this comment
is taken as enough. Revisit only if Hex ships a design for it or the issue is
closed without one. (Rule: ADR-0044 rule 5, restated in `CLAUDE.md`; posted only
on an explicit go.)

Upstream: Hex (`hex-bin` 3.4.0, Linux), as a comment on
[anomalyco/hex#788](https://github.com/anomalyco/hex/issues/788) ("Release the
microphone when idle automatically when it's a Bluetooth headset",
`needs-design`). Not a new issue: it asks for the same thing, and adds a case
#788 does not cover.

## Comment (as posted)

Another Linux data point, with two things the thread doesn't have yet.

**Setup:** Hex 3.4.0 on Omarchy 4.5.0 (Arch), Framework Desktop, Intel AX210.
Sony WF-1000XM6, which supports multipoint (connected to this computer and a
phone at once). Microphone row is System Default, and the headset is the system
default input. Mic mode is the default (`release_microphone_while_idle` false).

**1. The cost is not only muffled sound. A multipoint headset can't be used by
its other device.** With Hex idle, the card sat on `headset-head-unit` all day
(`pactl list cards`), and `pw-link -l` showed `hex:input_MONO` linked to
`bluez_input.58:18:62:63:C5:D0`. While that stayed up, the phone could not play
music or media through the headset. Setting `release_microphone_while_idle` to
true put the card back on `a2dp-sink` within a few seconds, and the phone worked
again.

**2. "Use another microphone instead of Bluetooth" was on and did not move the
idle stream.** `avoid_bluetooth_microphone` was true, yet the held stream was on
the headset. When I started a dictation, Hex reopened the device and logged
`the system default input is Bluetooth; using another microphone
bluetooth=WF-1000XM6 using=StreamCam Analog Stereo`, so the move only happened at
dictation start, not for the stream already held. This matches what ujo4eva
reported above. My guess, not verified: the stream was opened before the headset
connected and followed the system default to it when it did, and the check only
runs when the stream is opened.

**This isn't the "use another mic" case.** The headset's microphone is much
better than the other mic here, so I want dictation to use it. That means
`avoid_bluetooth_microphone` is not the answer for me. What I need is for Hex
not to hold the headset's mic while no dictation is running.

What works for me today: `avoid_bluetooth_microphone` false and
`release_microphone_while_idle` true. Each dictation then switches the headset to
hands-free for the length of the dictation, and it returns to A2DP about 2
seconds after (checked by starting and cancelling a dictation with
`hex dictation start` and `hex dictation cancel`). I did not measure the
start-up delay or whether the first words are clipped.

Suggestion, in line with the `needs-design` label: an auto-release only when the
held input is a Bluetooth headset, so everyone else keeps the always-open
default. Happy to test a build.

## Notes from before posting (kept for the record)

- Check on 3.5.2 first; `hex status` reports an update is available and I ran
  3.4.0.
- The guess in point 2 (stream opened before the headset connected) is not
  tested. Either test it, by disconnecting and reconnecting the headset with Hex
  idle, or leave the sentence as the guess it is.
- Do not name a distro without checking; `pacman -Q omarchy` gave 4.5.0-3.
