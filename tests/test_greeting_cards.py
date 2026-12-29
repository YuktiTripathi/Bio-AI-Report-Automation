"""Greeting-card payload validation and occasion mapping."""

from __future__ import annotations

import pytest

from modules.bioai_report.pdf_renderer.exceptions import PdfValidationError
from modules.bioai_report.pdf_renderer.greeting_cards import (
    CARD_KIND,
    build_card_html,
    is_card_payload,
    normalize_card_type,
    render_card_png,
    validate_card_payload,
)

SAMPLE = {
    "sender_name": "Aanya",
    "receiver_name": "Rohan",
    "relation": "Sister",
    "message": "Wishing you a beautiful celebration.",
    "occasion": "birthday",
}


def test_validate_card_payload_normalizes_occasion():
    card = validate_card_payload({**SAMPLE, "occasion": "Deepavali"})
    assert card["kind"] == CARD_KIND
    assert card["card_type"] == "diwali"
    assert card["title"] == "Happy Diwali"
    assert card["sender_name"] == "Aanya"


@pytest.mark.parametrize(
    "occasion,expected",
    [
        ("gift", "gift"),
        ("Gift Card", "gift"),
        ("birthday", "birthday"),
        ("bday", "birthday"),
        ("diwali", "diwali"),
        ("deepavali", "diwali"),
        ("christmas", "christmas"),
        ("Xmas", "christmas"),
        ("Merry Christmas", "christmas"),
        ("newyear", "newyear"),
        ("New Year", "newyear"),
        ("happy new year", "newyear"),
        ("NYE", "newyear"),
    ],
)
def test_normalize_card_type(occasion: str, expected: str):
    assert normalize_card_type(occasion) == expected


def test_validate_card_payload_requires_fields():
    with pytest.raises(PdfValidationError, match="Missing required fields"):
        validate_card_payload({"sender_name": "Aanya", "occasion": "gift"})


def test_unknown_occasion_rejected():
    with pytest.raises(PdfValidationError, match="occasion must be one of"):
        validate_card_payload({**SAMPLE, "occasion": "holi"})


def test_build_card_html_uses_local_background():
    card = validate_card_payload(SAMPLE)
    html = build_card_html(card)
    assert "Rohan" in html
    assert "FOR SISTER" in html
    assert "MANY HAPPY RETURNS" in html
    assert "Wishing you a beautiful celebration." in html
    assert "birthday.png" in html
    assert "logo_ring.svg" in html
    assert "white-space: pre-wrap" in html
    assert ".card__name" in html
    assert "white-space: nowrap" in html
    assert "transform: scale(" not in html.split(".card__logo-inner")[0]
    assert "figma.com" not in html


def test_message_keeps_typed_line_breaks():
    card = validate_card_payload(
        {
            **SAMPLE,
            "receiver_name": "Harshili Gada",
            "message": "heyaaaa what you doing..\nhappy diwali yoooooo meet soonhhh",
            "occasion": "diwali",
        }
    )
    html = build_card_html(card)
    assert "heyaaaa what you doing..\nhappy diwali yoooooo meet soonhhh" in html
    assert "<br" not in html


def test_is_card_payload():
    assert is_card_payload(validate_card_payload(SAMPLE))
    assert not is_card_payload({"patient": {"name": "X"}})


def test_render_card_png_is_exported():
    assert callable(render_card_png)


def test_accepts_name_sender_pdf_aliases():
    card = validate_card_payload(
        {
            "name": "Nigel Bedre",
            "relation": "Wifey",
            "pdf": "gift",
            "message": "Happy wedding anniversary honey",
            "sender": "Pratheek Nunes",
        }
    )
    assert card["receiver_name"] == "Nigel Bedre"
    assert card["sender_name"] == "Pratheek Nunes"
    assert card["card_type"] == "gift"


def test_christmas_card_html_uses_local_background():
    card = validate_card_payload(
        {
            **SAMPLE,
            "occasion": "christmas",
            "message": "For many more Christmases together.",
        }
    )
    assert card["card_type"] == "christmas"
    assert card["title"] == "Merry Christmas"
    html = build_card_html(card)
    assert "MERRY CHRISTMAS" in html
    assert "christmas.png" in html
    assert "#b3172f" in html
    assert "FOR SISTER" in html
    assert "For many more Christmases together." in html


def test_newyear_card_html_uses_local_background():
    card = validate_card_payload(
        {
            **SAMPLE,
            "occasion": "new year",
            "relation": "Mom",
            "receiver_name": "Their name",
            "sender_name": "Your name",
            "message": "Write your message",
        }
    )
    assert card["card_type"] == "newyear"
    assert card["title"] == "Happy New Year"
    html = build_card_html(card)
    assert "FOR MOM" in html
    assert "Their name" in html
    assert "Write your message" in html
    assert "Your name" in html
    assert "newyear.png" in html
    assert "logo_ring.svg" in html
    assert "HAPPY NEW YEAR" not in html
    assert "card--newyear" in html
    assert "figma.com" not in html
    assert "white-space: pre-wrap" in html
