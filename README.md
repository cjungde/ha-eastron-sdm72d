# Eastron SDM72D – Home Assistant Integration

HACS-kompatible Integration für den Eastron SDM72D 3-Phasen-Stromzähler via Modbus (TCP oder RTU).

## Sensoren

Die Integration legt ein Gerät **SDM72D** (Eastron, SDM72D-M-2) mit 41 Sensoren und einem Button an, geordnet nach Messgröße (Spannung, Strom, Leistung, Energie), je Gruppe L1 bis L3 vor den Summen- und Mittelwerten. Die 22 Standard-Sensoren sind sofort aktiv, die 19 weiteren (Spalte *Standard*) sind **standardmäßig deaktiviert** und lassen sich unter *Einstellungen → Geräte & Dienste → Entitäten* einzeln einschalten.

| Entity-ID | Messgröße | Einheit | State Class | Standard |
|---|---|---|---|---|
| **Spannung (Leiter–Neutral)** | | | | |
| `sensor.sdm72d_voltage_l1` | Spannung L1 | V | measurement | aktiv |
| `sensor.sdm72d_voltage_l2` | Spannung L2 | V | measurement | aktiv |
| `sensor.sdm72d_voltage_l3` | Spannung L3 | V | measurement | aktiv |
| `sensor.sdm72d_average_voltage` | Spannung, Mittel L-N | V | measurement | aktiv |
| **Spannung (Außenleiter)** | | | | |
| `sensor.sdm72d_voltage_l1_l2` | Außenleiterspannung L1-L2 | V | measurement | deaktiviert |
| `sensor.sdm72d_voltage_l2_l3` | Außenleiterspannung L2-L3 | V | measurement | deaktiviert |
| `sensor.sdm72d_voltage_l3_l1` | Außenleiterspannung L3-L1 | V | measurement | deaktiviert |
| `sensor.sdm72d_average_line_voltage` | Außenleiterspannung, Mittel | V | measurement | deaktiviert |
| **Strom** | | | | |
| `sensor.sdm72d_current_l1` | Stromstärke L1 | A | measurement | aktiv |
| `sensor.sdm72d_current_l2` | Stromstärke L2 | A | measurement | aktiv |
| `sensor.sdm72d_current_l3` | Stromstärke L3 | A | measurement | aktiv |
| `sensor.sdm72d_average_current` | Strom, Mittel | A | measurement | deaktiviert |
| `sensor.sdm72d_sum_of_line_currents` | Summe der Leiterströme | A | measurement | deaktiviert |
| `sensor.sdm72d_neutral_current` | Neutralleiterstrom | A | measurement | aktiv |
| **Wirkleistung** | | | | |
| `sensor.sdm72d_active_power_l1` | Wirkleistung L1 | W | measurement | aktiv |
| `sensor.sdm72d_active_power_l2` | Wirkleistung L2 | W | measurement | aktiv |
| `sensor.sdm72d_active_power_l3` | Wirkleistung L3 | W | measurement | aktiv |
| `sensor.sdm72d_active_power` | Wirkleistung gesamt | W | measurement | aktiv |
| `sensor.sdm72d_import_power` | Bezugsleistung | W | measurement | deaktiviert |
| `sensor.sdm72d_export_power` | Einspeiseleistung | W | measurement | deaktiviert |
| **Scheinleistung** | | | | |
| `sensor.sdm72d_apparent_power_l1` | Scheinleistung L1 | VA | measurement | deaktiviert |
| `sensor.sdm72d_apparent_power_l2` | Scheinleistung L2 | VA | measurement | deaktiviert |
| `sensor.sdm72d_apparent_power_l3` | Scheinleistung L3 | VA | measurement | deaktiviert |
| `sensor.sdm72d_apparent_power` | Scheinleistung gesamt | VA | measurement | aktiv |
| **Blindleistung** | | | | |
| `sensor.sdm72d_reactive_power_l1` | Blindleistung L1 | var | measurement | deaktiviert |
| `sensor.sdm72d_reactive_power_l2` | Blindleistung L2 | var | measurement | deaktiviert |
| `sensor.sdm72d_reactive_power_l3` | Blindleistung L3 | var | measurement | deaktiviert |
| `sensor.sdm72d_reactive_power` | Blindleistung gesamt | var | measurement | aktiv |
| **Leistungsfaktor** | | | | |
| `sensor.sdm72d_power_factor_l1` | Leistungsfaktor L1 | – | measurement | deaktiviert |
| `sensor.sdm72d_power_factor_l2` | Leistungsfaktor L2 | – | measurement | deaktiviert |
| `sensor.sdm72d_power_factor_l3` | Leistungsfaktor L3 | – | measurement | deaktiviert |
| `sensor.sdm72d_power_factor` | Leistungsfaktor gesamt | – | measurement | aktiv |
| **Frequenz** | | | | |
| `sensor.sdm72d_frequency` | Netzfrequenz | Hz | measurement | aktiv |
| **Energiezähler** | | | | |
| `sensor.sdm72d_import_energy` | Import-Energie | kWh | total_increasing | aktiv |
| `sensor.sdm72d_export_energy` | Export-Energie | kWh | total_increasing | aktiv |
| `sensor.sdm72d_total_energy` | Gesamtenergie (Import + Export) | kWh | total_increasing | aktiv |
| `sensor.sdm72d_net_energy` | Netto-Energie (Import − Export) | kWh | total | aktiv |
| `sensor.sdm72d_total_reactive_energy` | Blindenergie gesamt | kvarh | total_increasing | deaktiviert |
| **Rücksetzbare Energiezähler** | | | | |
| `sensor.sdm72d_resettable_import_energy` | Import, rücksetzbar | kWh | total_increasing | aktiv |
| `sensor.sdm72d_resettable_export_energy` | Export, rücksetzbar | kWh | total_increasing | aktiv |
| `sensor.sdm72d_resettable_total_energy` | Gesamtenergie, rücksetzbar | kWh | total_increasing | deaktiviert |

| Entity-ID | Funktion | Einheit | State Class | Standard |
|---|---|---|---|---|
| `button.sdm72d_reset_energy_counters` | Rücksetzbare Zähler löschen | – | – | deaktiviert |

**Entity-IDs:** Die Tabellen zeigen die IDs, wie sie Home Assistant aus dem Gerätenamen
bildet. Liegt das Gerät in einem Bereich, kann Home Assistant ihn bei *neu* angelegten
Entitäten voranstellen (z. B. `sensor.ug_heizung_sdm72d_voltage_l1_l2`). Bereits
bestehende Entitäten behalten ihre ID. Wer einheitliche Namen möchte, benennt die neuen
unter *Einstellungen → Geräte & Dienste → Entitäten* um (Entität öffnen → Zahnrad →
Entitäts-ID).

**Leistungsfaktor:** Der Zähler meldet je Phase den Verschiebungsfaktor (Wirk- zu
Wirk- und Blindleistung), der Gesamtwert `power_factor` dagegen das Verhältnis von Wirk-
zu Scheinleistung inklusive Oberschwingungen. Beide Werte sind deshalb bei nichtlinearen
Verbrauchern (z. B. Wechselrichter-Wärmepumpen) nicht direkt vergleichbar: gemessen
wurden etwa 0,99 je Phase gegenüber 0,92 gesamt.

`net_energy` trägt bewusst `total` statt `total_increasing`: der Wert kann fallen, sobald mehr exportiert als importiert wird.

## Voraussetzungen

* **Home Assistant 2026.10 oder neuer.** Die Integration bezieht ihre Modbus-Verbindung über `async_get_unit` der `modbus`-Integration und teilt sie sich dadurch mit anderen Integrationen am selben Bus. Diese API gibt es erst ab 2026.9 — das Minimum liegt trotzdem bei 2026.10, weil der Koordinator über `require_timeout` einen Timeout-Boden von 20 s setzt. Diese Methode fehlt in `modbus-connection` 4.10.0, das der gesamte 2026.9-Zweig pinnt; sie kam in 4.12.3, und 2026.10 pinnt 4.12.4. Ohne den Boden bleibt es beim Bibliotheksstandard von 10 s, der zu knapp ist, sobald mehrere Verbraucher hinter einem Lock serialisieren.
* **Keine zusätzliche Installation.** Das Manifest verlangt `modbus-connection>=4.12.3`. Diese Bibliothek bringt Home Assistant 2026.10 über die `modbus`-Integration bereits mit (Pin 4.12.4), deshalb wird beim Einrichten normalerweise nichts nachinstalliert. Die Registerkarte des Zählers liegt in `model.py` und `meter.py` im Integrationsverzeichnis.

  Bis einschließlich der Vorabversionen von 2.0.0 lag die Registerkarte in einer eigenen Distribution `eastron-sdm-modbus`. Das war sinnvoll, solange sie auch die Blockplanung trug — die kam mit der Umstellung auf die geteilte Verbindung an `modbus_connection.model` und ließ 133 Zeilen reine Deklaration zurück. Dafür eine Veröffentlichungskette zu unterhalten stand in keinem Verhältnis, also ist der Code hierher gezogen.

## Installation via HACS

1. HACS → **Integrations** → ⋮ → **Custom repositories**
2. Repository-URL eintragen, Kategorie **Integration**
3. Integration installieren, Home Assistant neu starten
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Eastron SDM72D**

## Migration von Modbus-YAML

1. Alle `modbus:`-Einträge für den Zähler aus der YAML-Konfiguration entfernen
2. Home Assistant neu starten
3. Integration über den Config-Flow einrichten

**Die Entity-IDs ändern sich dabei.** Die Integration vergibt eigene IDs nach dem
Schema `sensor.sdm72d_*`; die alten YAML-Namen (`sensor.e72d_*`) bleiben nicht
erhalten. Die vollständige Gegenüberstellung steht in
[`tools/entity_id_migration.md`](tools/entity_id_migration.md), und
[`tools/migrate_influxdb.py`](tools/migrate_influxdb.py) schreibt vorhandene
InfluxDB-Reihen auf die neuen Namen um.

Beim Umstieg von Version 1.x auf 2.0.0 ist dagegen **nichts zu migrieren**: die
Entity-IDs, ihre Historie und ihre Langzeitstatistik bleiben unverändert.

## Verbindungsparameter

**Modbus TCP:** IP-Adresse des Ethernet-Adapters, Port 502, Slave-ID des Zählers (Standard: 1)

**Modbus RTU (RS485):** Serieller Port (z.B. `/dev/ttyUSB0`), Baudrate 9600, Parität N, 1 Stoppbit, Slave-ID 1

## Modbus-Registerübersicht (SDM72D-M-2)

Alle Werte sind IEEE 754 Float32 über zwei Register, Big-Endian, gelesen als
Input-Register (FC04). Die Adressen sind Protokolladressen. Der Zähler
beantwortet höchstens 30 Parameter je Anfrage.

| Register | Messgröße |
|---|---|
| 0x0000 (0) | Spannung L1 |
| 0x0002 (2) | Spannung L2 |
| 0x0004 (4) | Spannung L3 |
| 0x0006 (6) | Stromstärke L1 |
| 0x0008 (8) | Stromstärke L2 |
| 0x000A (10) | Stromstärke L3 |
| 0x000C (12) | Wirkleistung L1 |
| 0x000E (14) | Wirkleistung L2 |
| 0x0010 (16) | Wirkleistung L3 |
| 0x0012 (18) bis 0x0016 (22) | Scheinleistung L1 bis L3 |
| 0x0018 (24) bis 0x001C (28) | Blindleistung L1 bis L3 |
| 0x001E (30) bis 0x0022 (34) | Leistungsfaktor L1 bis L3 |
| 0x002A (42) | Spannung, Mittel L-N |
| 0x002E (46) | Strom, Mittel |
| 0x0030 (48) | Summe der Leiterströme |
| 0x0034 (52) | Gesamtwirkleistung |
| 0x0038 (56) | Scheinleistung |
| 0x003C (60) | Blindleistung |
| 0x003E (62) | Leistungsfaktor |
| 0x0046 (70) | Frequenz |
| 0x0048 (72) | Import-Energie |
| 0x004A (74) | Export-Energie |
| 0x00C8 (200) bis 0x00CC (204) | Außenleiterspannung L1-L2, L2-L3, L3-L1 |
| 0x00CE (206) | Außenleiterspannung, Mittel |
| 0x00E0 (224) | Neutralleiterstrom |
| 0x0156 (342) | Gesamtenergie |
| 0x0158 (344) | Blindenergie gesamt |
| 0x0180 (384) | Gesamtenergie, rücksetzbar |
| 0x0184 (388) | Import, rücksetzbar |
| 0x0186 (390) | Export, rücksetzbar |
| 0x018C (396) | Netto-Energie |
| 0x0500 (1280) | Bezugsleistung |
| 0x0502 (1282) | Einspeiseleistung |

Der Neutralleiterstrom steht auf **0x00E0**, nicht auf 0x0030 — dort liegt die
Summe der Leiterströme, die bei unsymmetrischer Last davon abweicht.

Die rücksetzbaren Zähler löscht der Button über zwei Holding-Register: die
Freigabe (KPPA) auf 0x000E mit dem Zählerpasswort, danach 0x0003 auf 0xF010.
Letzteres ist schreibgeschützt ohne Antwort — der Zähler führt den Reset aus und
quittiert nicht.

### Zählerpasswort und Vorsicht beim Reset

Der Button **Reset Energy Counters** ist eine Konfigurations-Entität und
**standardmäßig deaktiviert**, weil ein Druck die Zähler endgültig löscht. Du
schaltest ihn unter *Einstellungen → Geräte & Dienste → Entitäten* ein. Er ist
nur verfügbar, solange der Zähler antwortet.

Die Freigabe schreibt das Zählerpasswort. Werkseinstellung ist `1000`; wurde es am
Zähler geändert, trägst du es unter **Konfigurieren** ein (*Zählerpasswort*).
Stimmt es nicht, meldet der Button einen Fehler in der Oberfläche.

Der Befehl `0x0003` auf `0xF010` heißt im V1.1-Protokoll „reset the resettable
energy“, im Handbuch des SDM72DM-V2 dagegen „Reset historical data / reset energy
info“. Ob er dort wirklich nur die rücksetzbaren Zähler löscht, ist nicht
dokumentiert: Notiere dir vor dem ersten Druck die Gesamtzähler (Import, Export,
Total kWh) und vergleiche sie danach.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
