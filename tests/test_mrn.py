from mrn_check.mrn import check, iso6346_check, iso6346_value, make


def test_iso6346_letter_values():
    assert iso6346_value("A") == 10
    assert iso6346_value("B") == 12
    assert iso6346_value("K") == 21
    assert iso6346_value("L") == 23
    assert iso6346_value("U") == 32
    assert iso6346_value("V") == 34
    assert iso6346_value("Z") == 38
    assert iso6346_value("9") == 9


def test_official_slovak_example():
    # Published by the Slovak Financial Directorate: body 99IT9876AB8890120, remainder 9.
    assert iso6346_check("99IT9876AB8890120") == "9"
    assert check("99IT9876AB88901209").ok
    assert make("99IT9876AB8890120") == "99IT9876AB88901209"


def test_xi_and_spaces():
    built = make("26XIABCDE1234567J")
    assert check(built).ok and check(built).country == "XI"
    assert check("99 IT 9876AB88901209").ok


def test_bad():
    assert check("").reason == "empty"
    assert check("99IT9876AB8890120").reason == "bad-length"
    assert check("99IT9876AB889012090").reason == "bad-length"
    assert check("99I19876AB88901209").reason == "bad-format"
    assert check("99XX9876AB88901209").reason == "unknown-country"
    assert check("99IT9876AB88901200").reason == "bad-check"
    assert check("99IT9876AB88901200").expected_check == "9"


def test_remainder_ten_maps_to_zero():
    # 26DE0000000000002 has weighted sum remainder 10, which the table maps to 0.
    body = "26DE0000000000002"
    from mrn_check.mrn import iso6346_value
    total = sum(iso6346_value(ch) * (2 ** i) for i, ch in enumerate(body))
    assert total % 11 == 10
    assert iso6346_check(body) == "0"
    assert make(body) == "26DE00000000000020"
    assert check("26DE00000000000020").ok


def test_roundtrip_many():
    for body in (
        "99IT9876AB8890120",
        "26DE1234567890ABC",
        "25GBAAAA11111111A",
        "24NL0000000000001",
        "26FRZZZZZZZZZZZZZ",
        "23BEA1B2C3D4E5F6J",
    ):
        built = make(body)
        r = check(built)
        assert r.ok, (body, r)
