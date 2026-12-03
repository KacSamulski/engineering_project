"""Kółko z kolorem wiodącym aplikacji - w prawym górnym rogu, obok "Deploy".

Zmienia tylko kolor wiodący (domyślnie czerwony): przyciski, suwaki, zaznaczenia.
Jasny / ciemny motyw zostaje bez zmian - kolor ustawiany jest osobno dla obu
(theme.light.primaryColor i theme.dark.primaryColor), więc przełącznik w
Settings działa jak wcześniej.

Opcje theme.* serwer wysyła przeglądarce na początku przeładowania - stąd st.rerun()
po zmianie. Są wspólne dla całego serwera (przy kilku kartach zmiana dotyczy
wszystkich) i nie są nigdzie zapisywane - po restarcie wraca kolor domyślny.
"""
import streamlit as st
from streamlit import config as st_config

DEFAULT_COLOR = "#FF4B4B"   # domyślny kolor wiodący Streamlita
OPTIONS = ("theme.light.primaryColor", "theme.dark.primaryColor")

_CSS = """
<style>
.st-key-accent_color {
    position: fixed;
    top: 0.85rem;
    right: 8.5rem;
    z-index: 1000000;
    width: auto;
}
.st-key-accent_color [data-testid="stColorPickerBlock"] {
    width: 1.6rem;
    height: 1.6rem;
    border-radius: 50%;
}
</style>
"""


def render_accent_color():
    """Rysuje kółko koloru (wywoływać w main.py, przed pg.run())."""
    current = st_config.get_option(OPTIONS[0]) or DEFAULT_COLOR
    st.markdown(_CSS, unsafe_allow_html=True)
    with st.container(key="accent_color"):
        color = st.color_picker("Kolor wiodący", value=current, key="accent_color_picker",
                                label_visibility="collapsed", help="Kolor wiodący aplikacji")
    if color.upper() != current.upper():
        value = None if color.upper() == DEFAULT_COLOR else color   # domyślny = brak ustawienia
        for opt in OPTIONS:
            st_config.set_option(opt, value)
        st.rerun()   # nowy kolor serwer wysyła na początku następnego przeładowania
