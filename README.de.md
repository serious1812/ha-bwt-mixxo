# BWT Mixxo Local

[English](README.md) · [Änderungsprotokoll](CHANGELOG.md) · [Testprotokoll](TESTING.md)

Inoffizielle Home-Assistant-Integration für das BWT Mixxo Ventil.

Die Integration verwendet Bluetooth Low Energy (BLE) und die
Bluetooth-Integration von Home Assistant, einschließlich aktiver
ESPHome-Bluetooth-Proxys.

Für das Auslesen der Messwerte sind weder ein BWT-Cloud-Konto
noch die IP-Adresse des Ventils, eine Portfreigabe oder eine
Internetverbindung erforderlich.

Das Ventil wird ausschließlich ausgelesen.
Eine Steuerung oder Änderung der Geräteeinstellungen erfolgt nicht.

**Status:** Veröffentlicht und an einem realen BWT Mixxo Gerät
getestet. Die Entwicklungstests umfassten einen 48-Stunden-
Stabilitätstest, die automatische Wiederverbindung und die
dauerhafte Speicherung der Verbrauchszähler.

Andere Hardware- und Firmwarevarianten wurden bisher nicht
unabhängig überprüft.

## Funktionen

- Vollständig lokale Bluetooth-Kommunikation
- Kein BWT-Cloud-Konto erforderlich
- Unterstützung aktiver ESPHome-Bluetooth-Proxys
- Gefilterter, ungefilterter und gesamter Wasserverbrauch
- Optionale Tages-, Monats- und Jahresverbrauchszähler
- Filterkapazität und verbleibende Restlaufzeit
- Berechneter Filterstatus
- Überwachung des Akkus der Fernbedienung
- Konfigurierbare Warnsensoren
- Automatische Wiederverbindung
- Dauerhafte Speicherung der Verbrauchszähler
- Geräte- und Verbindungsdiagnose
- Deutsche und englische Übersetzungen

## Installation

1. Öffne Einstellungen → Marketplace in Home Assistant.
2. Suche nach **BWT Mixxo Local**.
3. Installiere die Integration.
4. Starte Home Assistant neu.
5. Öffne Einstellungen → Geräte & Dienste → Integration hinzufügen.
6. Suche nach BWT Mixxo Local und folge den Einrichtungsschritten.

Bis zur Aufnahme in den Marketplace-Katalog kann
`serious1812/ha-bwt-mixxo` als benutzerdefiniertes
Repository hinzugefügt werden.

Bei Home Assistant 2026.10 und älter erfolgt die Installation
über HACS anstelle des Marketplace.

## Voraussetzungen

- Home Assistant 2026.8.3 oder neuer
- Lokaler Bluetooth-Adapter mit Unterstützung aktiver Verbindungen
  oder aktiver ESPHome-Bluetooth-Proxy

Nicht alle unterstützten Home-Assistant-Versionen wurden
unabhängig einem Praxistest unterzogen.

## Updates

Aktualisierungen werden über den Home Assistant Marketplace
oder HACS bereitgestellt.

1. Erstelle eine Sicherung von Home Assistant.
2. Installiere das verfügbare Update.
3. Starte Home Assistant neu.

Bestehende Konfigurationen, Entitäten und gespeicherte
Verbrauchszähler bleiben bei normalen Updates erhalten.

Die Integration darf vor einem Update nicht gelöscht werden.

## Verfügbare Entitäten

| Kategorie | Messwerte und Informationen |
| --- | --- |
| Wasserverbrauch | Gefilterter, ungefilterter und gesamter Wasserverbrauch sowie prozentualer Anteil des gefilterten Wassers am Gesamtverbrauch |
| Optionale Periodenverbrauchszähler | Gefilterter, ungefilterter und gesamter Verbrauch für Tag, Monat und Jahr (9 Sensoren) |
| Filter | Gesamtkapazität, Restkapazität in Litern und Prozent, prognostizierte Restlaufzeit, Ablaufdatum, Kalendertage bis zum Ablauf und berechneter Filterstatus |
| Fernbedienung | Akkuladung, Akkuspannung und Firmwareversion |
| Gerät und Verbindung | Ventil-Firmware, Hardwareversion, WLAN-Signalstärke, Bluetooth-Signalstärke, letzte erfolgreiche Characteristic-Abfrage und Produktcode |
| Gerätestatus | Originale Gerätestatuscodes, aktive Zustände und Wasserstagnation |
| Warnungen und Diagnose | Niedriger Akkustand, geringe Filterkapazität, bevorstehender oder überschrittener Filterablauf, Anzahl fehlgeschlagener Abfragen und betroffene Characteristic-IDs |

Das Ventil verfügt über eine feste Stromversorgung.
Die Akkuladung und Akkuspannung beziehen sich ausschließlich
auf die wiederaufladbare Fernbedienung.

Die Warnsensoren dienen der Information und verschicken
nicht automatisch Benachrichtigungen.

Die Bedeutung der herstellerspezifischen Gerätestatuscodes,
einschließlich des Codes 2000, wurde noch nicht offiziell
bestätigt.

Die Integration darf nicht als Sicherheits- oder
Leckageüberwachungssystem eingesetzt werden.

## Einstellungen

| Einstellung | Standard | Einstellbereich |
| --- | ---: | --- |
| Abfrageintervall | 60 Sekunden | 30–3600 Sekunden |
| Akkuwarnung Fernbedienung | 20 % | 0–100 % |
| Filterwarnung | 10 % | 0–100 % |
| Filterablaufwarnung | 30 Tage | 0–365 Tage |
| Integrierte Verbrauchszähler | Bei Neueinrichtung aktiviert, bei Updates bleibt die bisherige Einstellung erhalten | Ein/Aus |

Die Warnsensoren verwenden einen Kleiner-oder-gleich-Vergleich
mit dem eingestellten Schwellenwert.

Die Filterablaufwarnung basiert auf dem lokalen Kalenderdatum
und nicht auf der vom Gerät prognostizierten Restlaufzeit.

Beim Ändern der Einstellungen wird die Integration neu geladen.

Englische und deutsche Übersetzungen sind vorhanden.
Die Anzeige kann über die Sprach- und Entitätseinstellungen
von Home Assistant angepasst werden.

## Berechneter Filterstatus

Der berechnete Filterstatus ist unabhängig von den
originalen BWT-Gerätestatuscodes.

Er verwendet die zuletzt ausgelesenen Filterdaten der
Bluetooth-Characteristic `0402`.

Die Berechnung erfolgt unabhängig von den separat
konfigurierbaren Warn-Binärsensoren.

Die Warnschwellen orientieren sich an der
[BWT Mixxo Bedienungsanleitung, Abschnitt 4.3](https://www.bwt.com/media/01/cf/6d/1727187824/Manual%20BWT%20MIXXO.pdf#page=8).

| Zustand für Automationen | Bedeutung |
| --- | --- |
| `ok` | Alle drei Eingangswerte sind gültig. Das Restvolumen ist positiv, die Kapazität beträgt mindestens 10 % und die prognostizierte Restlaufzeit mindestens 14 Tage. |
| `warning` | Die verbleibende Filterkapazität beträgt weniger als 10 % oder die prognostizierte Restlaufzeit weniger als 14 Tage. |
| `replacement_required` | Das vom Gerät gemeldete Restvolumen beträgt exakt 0. Dieser Zustand besitzt die höchste Priorität. |
| `unavailable` | Die Abfrage ist fehlgeschlagen oder es liegen keine ausreichend gültigen Filterdaten vor. Fehlende Werte werden niemals durch 0 ersetzt. |

Eine auf 0 % gerundete Kapazitätsanzeige allein ist noch
kein Beweis dafür, dass das verbleibende Restvolumen
exakt 0 beträgt.

Gleiches gilt für eine prognostizierte Restlaufzeit
von 0 Tagen.

Ein eindeutig vorliegender Warnwert oder ein exakt
gemeldetes Nullvolumen wird auch dann berücksichtigt,
wenn ein anderer Messwert fehlt.

Aus fehlenden oder ungültigen Daten wird niemals
ein OK-Zustand abgeleitet.

Die angezeigten Namen und Zustandsbezeichnungen werden
übersetzt. Die Zustandswerte für Automationen bleiben
die oben genannten englischen Bezeichnungen.

Der Filterstatus ist eine **berechnete Wartungsinformation**.

Er ist keine direkte Wiedergabe der physischen LED-Anzeige,
kein entschlüsselter Herstellerfehlercode und keine
Beurteilung der Trinkwassersicherheit.

Das tatsächliche LED-Verhalten bei einer vollständig
erschöpften Filterkartusche wurde mit dieser Integration
noch nicht überprüft.

Die originalen Gerätestatuscodes `devState` und
`activeStates` bleiben weiterhin verfügbar.

Der Statuscode 2000 wurde während des normalen Betriebs
und verschiedener manuell ausgelöster Betriebszustände
beobachtet. Seine offizielle Bedeutung ist jedoch
noch nicht bekannt.

## Verbrauchserfassung und Speicherung

Kanal 1 entspricht dem gefilterten Wasserverbrauch.
Kanal 2 entspricht dem gesamten Wasserverbrauch.

Der ungefilterte Wasserverbrauch wird aus der Differenz
zwischen Kanal 2 und Kanal 1 berechnet.

Die vom Gerät ausgelesenen Verbrauchswerte liegen
in Millilitern vor.

Die integrierten Periodenverbrauchszähler verwenden
die Differenz zwischen vollständigen und gültigen
Gesamtzählerständen.

Die erste gültige Messung dient als Ausgangswert.
Vergangene Verbrauchsmengen werden nicht geschätzt
oder rückwirkend hinzugefügt.

Alle Berechnungen erfolgen in ganzen Millilitern.

Tages-, Monats- und Jahresgrenzen verwenden die in
Home Assistant eingestellte Zeitzone.

### Integrierte Verbrauchszähler

| Verbrauchsart | Tag | Monat | Jahr |
| --- | --- | --- | --- |
| Gefiltert | ✓ | ✓ | ✓ |
| Ungefiltert | ✓ | ✓ | ✓ |
| Gesamt | ✓ | ✓ | ✓ |

Die neun Verbrauchszähler werden für jede eingerichtete
Integration separat im Home-Assistant-Speicher gespeichert.

Die Speicherung erfolgt unabhängig von den Entity-IDs
und der Aufbewahrungsdauer des Recorders.

Daten werden gespeichert, wenn sich die Ausgangswerte
oder die Periodensummen ändern.

Eine wiederholte identische Abfrage erhöht die
Verbrauchszähler nicht.

Fehlende Messwerte werden nicht als zusätzlicher
Wasserverbrauch gewertet.

Die Verbrauchszähler sind erst wieder verfügbar,
wenn eine gültige Wertepaarung vorliegt und die
Speicherung erfolgreich war.

Nach einem Verbindungsausfall wird die positive
Verbrauchsdifferenz dem Zeitraum zugeordnet,
in dem sie erstmals wieder erfasst wird.

Bei einem Ausfall über eine Periodengrenze hinweg
kann der Verbrauch nicht rückwirkend exakt aufgeteilt werden.

Wenn ein Gerätezähler rückläufig ist oder sich die
Differenz des ungefilterten Verbrauchs verringert,
bleiben die bereits erfassten Periodensummen erhalten.

Die nicht eindeutig zuordenbare Verbrauchsdifferenz
wird übersprungen und der neue Messwert als
Ausgangswert übernommen.

Die Anzahl solcher Zählerunstetigkeiten kann über
die Diagnose abgerufen werden.

Bei vorübergehendem Deaktivieren und erneutem Aktivieren
der Verbrauchszähler bleibt der gespeicherte Ausgangswert
erhalten.

Der zwischenzeitlich entstandene Verbrauch kann bei der
nächsten gültigen Messung berücksichtigt werden.

Beim Löschen der Integration wird auch ihr interner
Zählerspeicher entfernt.

Ein normales Update, Neustart oder Neuladen der
Integration entfernt diesen Speicher nicht.

Eine Änderung der Home-Assistant-Zeitzone kann zum
Zurücksetzen der sichtbaren Periodenzähler führen.

### Anzeigepräzision

Die Litersensoren haben eine empfohlene Anzeigepräzision
von einer Nachkommastelle.

Die zugrunde liegenden Verbrauchsdaten behalten ihre
Auflösung von einem Milliliter.

Die Anzeigepräzision kann über die Entitätseinstellungen
von Home Assistant individuell angepasst werden.

### Verwendung im Wasser-Dashboard

Für das Home-Assistant-Wasser-Dashboard entweder

- den gesamten Wasserverbrauch

oder

- den gefilterten und ungefilterten Wasserverbrauch

verwenden.

Nicht alle drei Sensoren gleichzeitig hinzufügen,
da der Verbrauch sonst doppelt gezählt wird.

Die Periodenverbrauchszähler zeigen den Verbrauch
innerhalb bestimmter Zeiträume an.

Überlappende Zeiträume oder mehrere Zähler, die
denselben Verbrauch erfassen, dürfen nicht
zusammengezählt werden.

## Fehlerbehandlung

Wenn keine neuen Messwerte angezeigt werden:

- Überprüfe, ob der Bluetooth-Proxy das Gerät erkennt
  und aktive Verbindungen unterstützt.
- Prüfe die Bluetooth-Reichweite.
- Trenne gegebenenfalls andere aktive Bluetooth-Verbindungen.
- Warte auf den nächsten Abfragezyklus.
- Überprüfe die Home-Assistant-Protokolle.

Wenn einzelne Bluetooth-Characteristics nicht gelesen
werden können, werden die betroffenen Entitäten
als nicht verfügbar angezeigt.

Erfolgreich ausgelesene Werte anderer Characteristics
werden weiterhin aktualisiert.

Der Zeitstempel der letzten erfolgreichen Abfrage
bezeichnet mindestens eine erfolgreich gelesene
Characteristic, nicht zwingend eine vollständige
Abfrage sämtlicher Messwerte.

Die originalen Gerätestatuscodes werden unverändert
angezeigt, bis ihre Bedeutung vom Hersteller
bestätigt wurde.

## Diagnose und Datenschutz

Für die Fehleranalyse kann die Integrationsdiagnose
über Home Assistant heruntergeladen werden.

Die Diagnose enthält unter anderem:

- Firmwareinformationen
- Originale Gerätestatuscodes
- Informationen zu fehlgeschlagenen Bluetooth-Abfragen
- Betroffene Characteristic-IDs
- Unregelmäßigkeiten der Verbrauchszähler

Die Integrationsdiagnose enthält keine:

- WLAN-SSID
- MAC-Adressen
- IP-Adressen
- Produktcodes
- IoT-Gerätekennungen
- Unverarbeiteten Bluetooth-Nutzdaten
- Verbrauchsmengen

Home Assistant kann zusätzliche allgemeine
Systeminformationen in die Diagnosedatei aufnehmen.

Vor dem öffentlichen Teilen einer Diagnosedatei sollte
daher deren gesamter Inhalt auf persönliche
Informationen überprüft werden.

## Technische Referenzen

- [Home Assistant Entitätsübersetzungen](https://developers.home-assistant.io/docs/core/integration-quality-scale/rules/entity-translations/)
- [Sensorklassen und Anzeigepräzision](https://developers.home-assistant.io/docs/core/entity/sensor/)
- [HACS Integrationsanforderungen](https://www.hacs.xyz/docs/publish/integration/)

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE).

BWT Mixxo Local ist eine unabhängige und inoffizielle
Community-Integration für Home Assistant.

Es besteht keine Verbindung zum Hersteller BWT.

Es werden keine BWT-Logos oder originalen Produktfotos
weiterverbreitet.

Das verwendete generische Wassertropfen-Symbol ist
Community-Grafik.

BWT und Mixxo sind Bezeichnungen ihrer jeweiligen
Rechteinhaber.
