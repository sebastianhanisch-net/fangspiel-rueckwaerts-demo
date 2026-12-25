"""Permalink (Begrenzen), Presets (Schnellstart) und die Stände der Regler unter den Bildern.

Gewählt wird das Netz nur über den Schnellstart. Die Regler (Abbauschritt, Rückwärtsschritt, Station des Jägers) sind Ansichtsregler: Sie heben den gewählten
Schnellstart nicht auf. Ihre Grenzen hängen vom Netz ab, deshalb hat jeder je Netz einen eigenen Schlüssel."""

from dataclasses import dataclass

import streamlit as st

import frw_constants as C

ANSICHT_REGLER = ("abbau", "schritt", "station")


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    options: tuple = ()           # erlaubte Werte


SETTING_SPECS = {"netz_wahl": SettingSpec("netz", str, C.DEFAULT_NETZ, options=tuple(C.NETZ_NAMEN))}
PRESET_KEYS = {"netz": "netz_wahl"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Netz aus der Adresszeile übernehmen, die Regler-Werte für `ansicht_vorbereiten` merken. Unbekanntes wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            value = qp[spec.url_param]
            if value in spec.options:
                st.session_state[state_key] = value
    vorgemerkt = {}
    for name in ANSICHT_REGLER:
        if name in qp:
            try:
                vorgemerkt[name] = int(qp[name])
            except (ValueError, TypeError):
                pass
    st.session_state["permalink_ansicht"] = vorgemerkt
    st.session_state["permalink_loaded"] = True


def ansicht_schluessel(name: str, netz: str) -> str:
    return f"{name}_{netz}"


def ansicht_vorbereiten(netz: str, grenzen: dict):
    """Setzt vor dem Zeichnen jeden Ansichtsregler auf einen gültigen Wert: aus der Adresszeile, sonst den bisherigen oder die Vorgabe, begrenzt."""
    vorgemerkt = st.session_state.pop("permalink_ansicht", {})
    for name, (lo, hi, vorgabe) in grenzen.items():
        key = ansicht_schluessel(name, netz)
        wert = vorgemerkt.get(name, st.session_state.get(key, vorgabe))
        st.session_state[key] = min(hi, max(lo, wert))


def sync_query_params(netz: str, ansicht: dict):
    """Die Adresszeile spiegelt das Netz und die Ansichtsregler."""
    try:
        st.query_params["netz"] = netz
        for name, wert in ansicht.items():
            st.query_params[name] = str(wert)
    except Exception:
        pass


def apply_preset(name):
    """Setzt das Netz und alle Ansichtsregler auf ihre Vorgaben zurück."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)
    for netz in C.NETZ_NAMEN:
        for regler in ANSICHT_REGLER:
            st.session_state.pop(ansicht_schluessel(regler, netz), None)


def aktives_preset():
    """Name des Presets, dessen Netz gerade gewählt ist, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
               for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das gewählte Netz ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Netz wählen:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
