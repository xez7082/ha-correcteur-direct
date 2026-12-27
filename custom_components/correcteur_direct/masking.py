"""Masquage local des données sensibles avant tout envoi à Mistral."""
from __future__ import annotations

import re

MARQUE = "‹"  # tout texte masqué commence par ce caractère

# Noms sensibles. Les plus parlants acceptent un préfixe : mqtt_password, wifi_password…
_NOMS = (
    r"([\w-]*(?:password|passwd|passphrase|mot_de_passe|motdepasse|token|api[_-]?key|secret|"
    r"private_key|access_key|encryption_key|network_key|webhook_id|authorization)|"
    r"(?:[\w-]+[_-])?(?:pwd|pass|username|login|e-?mail)|"
    r"auth|cle|clé|key|pin|user|identifiant)"
)
_CLE = r"(?i)(?<![!\w])(\\?[\"']?)" + _NOMS + r"(\\?[\"']?)"

_REGLES: list[tuple[re.Pattern[str], str]] = [
    # URL avec identifiants : https://user:pass@hote
    (re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/'\"@:]+:[^\s/'\"@]+@"), r"\1‹IDENTIFIANTS›@"),
    # Jetons JWT (jetons longue durée Home Assistant, etc.)
    (re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"), "‹JETON›"),
    # En-tête Authorization
    (re.compile(r"(?i)\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}"), r"\1 ‹MASQUÉ›"),
    # clé: "valeur entière entre guillemets", y compris avec des espaces et en JSON échappé
    (
        re.compile(_CLE + r"([ \t]*[:=][ \t]*)(\\?[\"'])(?:(?!\5)(?:\\.|[^\n]))*\5"),
        r"\1\2\3\4\5‹MASQUÉ›\5",
    ),
    # Ligne YAML « clé: valeur avec des espaces » : toute la valeur, sauf un commentaire
    (
        re.compile(
            r"(?m)^([ \t]*(?:- )?)" + _NOMS + r"([ \t]*:[ \t]+)(?![!|>{\[\"'‹])"
            r"[^\n]+?(?=[ \t]+#|[ \t]*$)", re.I
        ),
        r"\1\2\3‹MASQUÉ›",
    ),
    # Code d'alarme ou de serrure (« status code: 404 » reste lisible)
    (re.compile(r"(?im)^([ \t]*(?:- )?code[ \t]*:[ \t]*)(?!!secret)[^\s#{][^\n#]*"), r"\1‹MASQUÉ›"),
    # clé=valeur ou clé valeur ailleurs dans un message
    (
        re.compile(
            _CLE + r"([ \t]*[:=][ \t]*|[ \t]+)(?!!secret|‹)(\\?[\"']?)(?!‹)([^\s,'\"\\}\]]+)"
        ),
        r"\1\2\3\4\5‹MASQUÉ›",
    ),
    # Adresses e-mail
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "‹EMAIL›"),
    # Adresses MAC
    (re.compile(r"\b[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}\b"), "‹MAC›"),
    # Adresses IPv4
    (re.compile(r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"), "‹IP›"),
    # Longues chaînes aléatoires (clés API, numéros de série)
    (re.compile(r"\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{28,}\b"), "‹CLÉ›"),
    # Coordonnées GPS (latitude/longitude)
    (re.compile(r"(?i)\b(latitude|longitude|lat|lon|lng)(\s*[:=]\s*)-?\d{1,3}\.\d{3,}"), r"\1\2‹GPS›"),
]


def masquer(texte: str | None) -> str:
    """Retourne le texte avec les données sensibles remplacées."""
    if not texte:
        return ""
    for motif, remplacement in _REGLES:
        texte = motif.sub(remplacement, texte)
    return texte


def contient_masque(texte: str | None) -> bool:
    """Vrai si le texte contient une valeur masquée (donc inutilisable tel quel)."""
    return bool(texte) and MARQUE in texte
