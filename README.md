# Blue Riiot Pools (Home Assistant)

Home-Assistant-Integration für **mehrere Pools** eines Blue-Riiot-/Blue-Connect-Kontos
(inoffizielle Cloud-Schnittstelle, `api.riiotlabs.com`).

Pro Pool entstehen ein Gerät und diese Sensoren:

| Sensor | Einheit |
|---|---|
| Temperatur | °C |
| pH | – |
| Redox (ORP) | mV |
| Leitfähigkeit | µS/cm |
| Salzgehalt (falls vorhanden) | g/l |
| Letzte Messung | Zeitstempel |

Messwerte, die die Cloud als abgelaufen (`expired`) meldet, erscheinen als *nicht verfügbar*.
Attribute: Trend, Soll-/Warnbereiche, Zeitstempel.

## Installation

1. Ordner `custom_components/blueriiot_pools` nach `/config/custom_components/` kopieren (oder per HACS als eigenes Repository hinzufügen).
2. Home Assistant neu starten.
3. Einstellungen → Geräte & Dienste → Integration hinzufügen → **Blue Riiot Pools** → E-Mail und Passwort der Blue-Riiot-App.

Abfrage alle 30 Minuten. Die Zugangsdaten liegen nur im Konfigurationseintrag von Home Assistant.

## Hinweise

- Die Schnittstelle ist nicht offiziell dokumentiert und kann sich ändern.
- Anmelde- und Signierverfahren orientieren sich an [python-blueconnect](https://github.com/marcelveldt/python-blueconnect).
- Benötigt das Python-Paket `aws-request-signer` (wird von HA automatisch installiert).
