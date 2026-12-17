import answers


def test_every_question_has_an_answer():
    given = {name: value for name, value in vars(answers).items() if name.isupper()}
    assert len(given) == 8
    empty = [
        name for name, value in given.items() if value in ("", None) or value is not False and value == 0
    ]
    assert not empty, "still empty: " + ", ".join(empty)
