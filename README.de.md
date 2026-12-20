# BWT Mixxo Local — Version 1.0.0

[English](README.md) · [Änderungen](CHANGELOG.md) · [Testprotokoll](TESTING.md) · [Veröffentlichung](PUBLISHING.md)

Inoffizielle Home-Assistant-Integration für das BWT Mixxo Ventil. Die Werte werden rein lokal über Bluetooth Low Energy ausgelesen, beispielsweise über einen aktiven ESPHome-Bluetooth-Proxy. Kein Cloud-Konto, keine IP-Adresse des Ventils und keine Portfreigabe notwendig. Das Ventil wird nicht gesteuert oder verändert.

**Veröffentlichungskandidat:** 0.3.0 und 0.4.0 haben nach Rückmeldung des Projektinhabers jeweils den 48-Stunden-Praxistest an einem Gerät bestanden. Der neue Filterstatus in 1.0.0 ist automatisiert getestet; der abschließende Test am realen Gerät und die externe GitHub-/HACS-Validierung stehen noch aus.

## Update von 0.4.0 oder 0.3.0 – vorhandene Installation

1. Erstelle eine HA-Sicherung. Die Integration **nicht löschen**.
2. Lade die ZIP-Datei in das HA-Konfigurationsverzeichnis `/config` (z. B. per Samba).
3. Sichere den vorhandenen Integrationsordner und kopiere nur die neuen Integrationsdateien:

```sh
backup_dir="/config/bwt_mixxo_backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$backup_dir"
cp -a /config/custom_components/bwt_mixxo "$backup_dir/"
unzip -o /config/bwt_mixxo_1.0.0.zip 'custom_components/bwt_mixxo/*' -d /config
ha core check
```

Wenn die Konfigurationsprüfung erfolgreich ist:

```sh
ha core restart
```

Alle vorhandenen Unique-IDs (26 bisherige Entitäten und 9 optionale Verbrauchszähler), Gerätezuordnungen und der Zählerspeicher bleiben unverändert. Der Filterstatus kommt als neue Entität hinzu. Bestehende Entity-IDs und die Recorder-Historie sollten daher erhalten bleiben. Eine neue Einrichtung ist nicht notwendig. Kein bestehender YAML-Code oder Dashboard wird verändert.

## Die bisherigen Verbrauchszähler behalten

Bei einem Update von 0.4.0 bleibt die Einstellung der neun integrierten Verbrauchszähler einschließlich der gespeicherten Zählerstände erhalten. Nur bei einem direkten Update von 0.3.0 bleiben sie zunächst **ausgeschaltet**. Dein bisheriges `bwt_mixxo_verbrauch.yaml` oder vorhandene Verbrauchszähler-Helfer kannst du unverändert weiterverwenden.

Wenn du die integrierten Zähler noch nicht aktiviert hast und ausprobieren möchtest, öffne Einstellungen → Geräte & Dienste → BWT Mixxo → Konfigurieren und aktiviere die integrierten Verbrauchszähler.

| Verbrauchsart | Tag | Monat | Jahr |
| --- | --- | --- | --- |
| Gefiltert | ✓ | ✓ | ✓ |
| Ungefiltert | ✓ | ✓ | ✓ |
| Gesamt | ✓ | ✓ | ✓ |

Bei erstmaliger Aktivierung starten die Zähler mit der ersten gültigen Messung bei 0 L. Sie übernehmen keine vergangenen Tages-, Monats- oder Jahreswerte. Du kannst sie zum Vergleich parallel zu deinen alten Helfern betreiben. Erst danach die Entity-IDs im Dashboard auf die neuen Sensoren umstellen, falls gewünscht. Die alten Helfer nicht vorschnell löschen.

## Anzeige und Einstellungen

Die Litersensoren haben eine empfohlene Anzeigepräzision von **einer Nachkommastelle**; die Messgenauigkeit von 1 ml bleibt erhalten. Bei bereits individuell eingestellter Präzision, alten YAML-Verbrauchszählern oder eigenen Dashboard-Karten gegebenenfalls die Anzeige dort manuell auf eine Nachkommastelle ändern.

| Option | Standard |
| --- | --- |
| Abfrageintervall | 60 s (30–3600 s) |
| Akkuwarnung Fernbedienung | ≤ 20% |
| Filterwarnung | ≤ 10% |
| Filterablaufwarnung | ≤ 30 Tage |
| Integrierte Verbrauchszähler | bei Update bisherige Einstellung, bei Neueinrichtung standardmäßig an |

Die Akkuladung und Akkuspannung beziehen sich auf die **Fernbedienung**, nicht auf das netzbetriebene Ventil. Die Statuscodes (z. B. 2000) werden weiterhin unverändert angezeigt. Keine Bedeutung ist erfunden; die offizielle Zuordnung ist noch offen.

Englische und deutsche Übersetzungen sind vorhanden. Bereits manuell vergebene Namen bleiben bestehen. Die Warnsensoren melden Zustände, verschicken aber nicht automatisch Benachrichtigungen.

## Berechneter Filterstatus (neu in 1.0.0)

Der neue Sensor verwendet die aktuell ausgelesenen Filterdaten der Characteristic `0402` – nicht die unbekannten Gerätestatuscodes. Die Warnbeispiele orientieren sich an der [BWT-Mixxo-Bedienungsanleitung, Abschnitt 4.3](https://www.bwt.com/media/01/cf/6d/1727187824/Manual%20BWT%20MIXXO.pdf#page=8).

| Zustand für Automationen | Anzeige | Kriterium |
| --- | --- | --- |
| `ok` | OK | Alle drei Werte gültig; Restvolumen positiv, mindestens 10 % und mindestens 14 Tage Prognose |
| `warning` | Bald wechseln | Weniger als 10 % oder weniger als 14 Tage Restlaufzeit |
| `replacement_required` | Filterwechsel erforderlich | Exakt gemeldetes Restvolumen ist null – hat Vorrang |
| `unavailable` | Nicht verfügbar | Fehlende oder ungültige Daten bzw. Bluetooth-Ausfall |

Eine auf 0 % gerundete Kapazitätsanzeige allein ist noch kein Beweis für null verbleibende Milliliter. Gleiches gilt für eine Prognose von 0 Tagen. Ein eindeutig vorliegender Warnwert bzw. exakt gemeldetes Nullvolumen wird auch dann angezeigt, wenn ein anderer Messwert fehlt. Ansonsten wird nie aus fehlenden Daten ein OK abgeleitet.

Der Filterstatus ist eine **berechnete Wartungsinformation**, keine direkte Wiedergabe der LED, kein entschlüsselter BWT-Fehlercode und keine Trinkwasser-Sicherheitsbewertung. Die tatsächliche LED bei erschöpftem Filter wurde noch nicht mit dieser Integration geprüft. Die vorhandenen einstellbaren Warn-Binärsensoren bleiben unverändert; für den neuen Status gelten die festen oben genannten Schwellenwerte.

Der offizielle Statuscode 2000 und die aktiven Codes bleiben als separate Entitäten unverändert verfügbar.

## So funktionieren die integrierten Zähler

- Kanal 1: gefiltertes Wasser. Kanal 2: Gesamtwasser. Ungefiltert: Kanal 2 minus Kanal 1.
- Alle Differenzen werden in ganzen Millilitern berechnet und unabhängig von den Entity-IDs gespeichert.
- Nach Neustart werden Basiswert und Periodenzähler aus HA Storage geladen.
- Wiederholte identische Abfragen werden nicht doppelt gezählt.
- Tages-, Monats- und Jahresgrenzen verwenden die HA-Zeitzone.
- Bei Ausfall über eine Periodengrenze hinweg ist die genaue Zuordnung nicht rekonstruierbar; die Differenz wird dem Zeitraum der nächsten erfolgreichen Abfrage zugerechnet.
- Bei rückläufigen Zählern oder einem rückläufigen Unterschied wird konservativ eine neue Basis gesetzt, ohne fraglichen Verbrauch hinzuzurechnen. Bisherige Periodensummen bleiben erhalten.
- Bei fehlerhafter/fehlender Messung werden die betroffenen neuen Zähler als nicht verfügbar angezeigt. Wird ein Zähler ganz deaktiviert und später erneut aktiviert, bleibt seine gespeicherte Basis bestehen; etwaiger Zwischenverbrauch wird bei der nächsten gültigen Abfrage erfasst.
- Löschen der Integration entfernt auch ihren internen Zählerspeicher. Ein normales Update, Neustart oder Neuladen nicht.
- Im Wasser-Dashboard nur Gesamtwasser ODER gefiltert plus ungefiltert verwenden. Nicht alle drei, sonst zählt man doppelt.

## Neueinrichtung

HA Bluetooth und einen erreichbaren Adapter oder ESPHome-Proxy mit `bluetooth_proxy: { active: true }` einrichten. Die Dateien unter `custom_components/bwt_mixxo` kopieren. HA neu starten. BWT Mixxo unter Geräte & Dienste hinzufügen; automatische Erkennung oder echte BLE-MAC-Adresse verwenden (nicht die Wi-Fi-MAC). Bei Neueinrichtung können die Verbrauchszähler direkt aktiviert werden.

Zielversion HA 2026.8.3 oder neuer (konservativer Mindestwert; nicht jede HA-Version wurde separat im Praxistest bestätigt). Das Smartphone sollte nicht gleichzeitig per BLE verbunden sein, wenn es die Verbindung belegt.

## Fehlerbehandlung und Rückkehr zur alten Version

- Aktive BLE-Verbindung und Reichweite des Proxys prüfen.
- Der Zeitstempel bezeichnet mindestens eine erfolgreiche Characteristic, nicht zwingend eine vollständige Abfrage.
- Einzelne fehlende Werte werden nicht mit alten Daten ersetzt.
- Die Diagnose enthält u. a. Firmware, rohe Statuscodes, fehlgeschlagene Characteristic-IDs und Zählerdiskontinuitäten, aber keine privaten Gerätekennungen, WLAN-Daten oder Verbrauchsmengen aus dieser Integration. Vor dem Teilen die gesamte heruntergeladene HA-Diagnose prüfen.
- Bei Problemen HA-Sicherung oder gesicherten Integrationsordner wiederherstellen und HA neu starten. Nicht die Integration entfernen. Die bisherigen YAML-Zähler sind davon unberührt.

## HACS und Lizenz

Das Repository ist für [serious1812/ha-bwt-mixxo](https://github.com/serious1812/ha-bwt-mixxo) vorbereitet und steht unter [MIT-Lizenz](LICENSE). Sobald Repository und Release öffentlich verfügbar sind, kann die URL in HACS als benutzerdefiniertes Repository der Kategorie Integration hinzugefügt werden. Die Aufnahme in die offizielle HACS-Liste ist ein separater Schritt.

Es wurde noch nichts öffentlich hochgeladen. Die externe Validierung und der abschließende Praxistest sind vor der Freigabe durchzuführen. Siehe [PUBLISHING.md](PUBLISHING.md). Das Archiv enthält ein generisches, inoffizielles Wassersymbol, keine herstellereigenen Logos.
