"""Whisper writes numbers its own way: «40 000», «9%»; the caption says them in words (20.12.2026, ep02)."""
from factory.translit import word_diff


def test_grouped_thousands_and_percent_match_their_words():
    assert word_diff("Сорок тысяч лет культивации.", "40 000 лет культивации.") == []
    assert word_diff("плюс девять процентов", "плюс 9%") == []
    assert word_diff("падает на восемь процентов", "падает на 8 %") == []


def test_a_word_heard_apart_with_one_letter_off_is_the_same_word():
    assert word_diff("забрал израненного мастера", "забрал из раненого мастера") == []


def test_a_stress_mark_of_the_voice_spelling_is_not_a_word_break():
    assert word_diff("Ли Я+о живёт", "Ли Яо живет") == []


def test_a_missing_word_is_still_found():
    assert word_diff("мощь плюс одиннадцать", "мощь плюс 11%") == [("", "процентов")]
