
def calculate_new_bpm(old_bpm: float, semitones: float) -> float:
    """Return the tempo after shifting a song by `semitones`.

    Tempo follows pitch, so it scales by 2 ** (semitones / 12):
    +12 semitones (one octave up) doubles the BPM.
    """
    if old_bpm <= 0:
        return 0.0

    return old_bpm * 2 ** (semitones / 12)
