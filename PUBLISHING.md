# Publishing BWT Mixxo Local 1.0.0

**Repository:** `serious1812/ha-bwt-mixxo`  
**License:** MIT  
**Release tag:** `v1.0.0`  
**Description:** Local Bluetooth integration for the BWT Mixxo water valve in Home Assistant.

The repository metadata and license are now set. This archive can be installed locally as is. It is not yet a published HACS integration and has not passed external HACS or hassfest validation.

## Schritt 1 — Lokal abschließend testen

- 1.0.0 wie in README.de.md beschrieben über 0.4.0 installieren.
- Neuen Filterstatus, alte Entitäten, Verbrauchswerte, Neustart und Verbindungswiederherstellung kontrollieren.
- Tests aus TESTING.md dokumentieren. Gelb/Rot erst bei natürlichem Erreichen der entsprechenden realen Filterwerte überprüfen, ohne den Filterstatus zu manipulieren.
- Vor der Freigabe prüfen, ob der angegebene HA-Mindeststand 2026.8.3 tatsächlich unterstützt wird.

## Schritt 2 — GitHub-Repository anlegen

1. Auf GitHub unter dem eigenen Konto `serious1812` das Repository `ha-bwt-mixxo` erstellen. Zunächst privat möglich; erst zur gewünschten Veröffentlichung öffentlich machen. Issues aktiviert lassen.
2. ZIP auf dem PC vollständig entpacken. **Alle Dateien und Verzeichnisse aus der Archivwurzel** in die Repository-Wurzel übertragen (nicht die ZIP allein und keinen zusätzlichen übergeordneten Ordner). Auch `.github` und `.gitignore` mit übertragen. Keine lokalen HA-Daten, Backups oder persönlichen Dashboards hochladen.
3. Repository-Beschreibung und Topics setzen, z. B. `home-assistant`, `hacs`, `bluetooth`, `bwt`.
4. Manifest prüfen: Dokumentations-URL, Issues-URL und Codeowners zeigen bereits auf das vereinbarte Repository. Die hinterlegte MIT-Lizenz verwendet den GitHub-Namen als Rechteinhaber.
5. Unter Actions die Unit Tests sowie den Workflow "Release validation" starten. Fehler beheben, bis die externen Prüfungen erfolgreich sind.

## Schritt 3 — Release und HACS

1. Sobald die lokalen Tests und die Validierung stimmen, das Repository öffentlich machen. Ein GitHub-Release mit Tag `v1.0.0` auf dem validierten Stand erstellen; Manifest-Version ist `1.0.0`. RELEASE_NOTES.md kann als Beschreibung verwendet werden.
2. Optional die bereitgestellte manuelle ZIP-Datei als Release-Anhang beifügen (HACS verwendet bei dieser Standardstruktur den Repository-Inhalt bzw. den Release-Tag, nicht zwingend einen separat hochgeladenen ZIP-Anhang).
3. In HACS ein benutzerdefiniertes Repository hinzufügen: `https://github.com/serious1812/ha-bwt-mixxo`, Kategorie Integration. Installation in einer sauberen HA-Testumgebung prüfen, bevor das Repository verbreitet wird.
4. Eine Aufnahme in die standardmäßige HACS-Liste separat beantragen. Keine automatische Aufnahme oder Genehmigung voraussetzen.

The same procedure can also be followed in English using the official references:
- https://www.hacs.xyz/docs/publish/integration/
- https://www.hacs.xyz/docs/publish/start/
- https://www.hacs.xyz/docs/publish/action/
- https://developers.home-assistant.io/docs/creating_integration_manifest/

This community project uses a generic water-drop icon and is not affiliated with or supported by BWT. Do not include private device data, raw captures or personalized configuration in the public repository. All publication and acceptance checks remain the owner's responsibility.
