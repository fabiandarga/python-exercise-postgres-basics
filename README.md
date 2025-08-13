# PostgreSQL mit Python - Grundlagen Übung

## Vorbereitung

### 1. PostgreSQL Docker Container starten
```bash
# PostgreSQL Container erstellen und starten
docker run --name postgres-dev \
  -e POSTGRES_DB=testdb \
  -e POSTGRES_USER=testuser \
  -e POSTGRES_PASSWORD=testpassword \
  -p 5432:5432 \
  -d postgres:15

# Container-Status prüfen
docker ps
```

### 2. Python-Bibliothek installieren
```bash
python -m pip install psycopg2-binary
```
! Eventuell `python3 -m pip` 

### 3. Container-Verwaltung (nützliche Befehle)
```bash
# Container stoppen
docker stop postgres-dev

# Container starten (falls bereits erstellt)
docker start postgres-dev

# Container löschen (falls nötig)
docker rm postgres-dev
```

## Übung 1: Verbindung zur Datenbank

Erstelle eine neue Python-Datei (`database_test.py`) und kopiere folgenden Code:

```python
import psycopg2
from psycopg2 import sql

# Verbindungsparameter
DB_HOST = "localhost"
DB_NAME = "testdb"
DB_USER = "testuser"
DB_PASSWORD = "testpassword"

def verbindung_testen():
    """Testet die Verbindung zur PostgreSQL-Datenbank"""
    try:
        # Verbindung zur Datenbank herstellen
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        print("✅ Verbindung zur Datenbank erfolgreich!")
        
        # Cursor erstellen (für SQL-Befehle)
        cursor = conn.cursor()
        
        # Datenbankversion abfragen
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"PostgreSQL Version: {version[0]}")
        
        # Verbindung schließen
        cursor.close()
        conn.close()
        print("✅ Verbindung geschlossen")
        
    except Exception as error:
        print(f"❌ Fehler bei der Verbindung: {error}")

# Test ausführen
if __name__ == "__main__":
    verbindung_testen()
```

**Führe das Programm aus und prüfe, ob die Verbindung funktioniert.**

## Übung 2: Tabelle erstellen

Erweitere deine `database_test.py` um folgende Funktion:

```python
def tabelle_erstellen():
    """Erstellt eine Tabelle für Mitarbeiter"""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Tabelle erstellen (falls sie noch nicht existiert)
        create_table_query = '''
        CREATE TABLE IF NOT EXISTS mitarbeiter (
            id SERIAL PRIMARY KEY,
            vorname VARCHAR(50) NOT NULL,
            nachname VARCHAR(50) NOT NULL,
            abteilung VARCHAR(50),
            gehalt DECIMAL(10,2),
            einstellungsdatum DATE
        );
        '''
        
        cursor.execute(create_table_query)
        conn.commit()  # Änderungen speichern
        
        print("✅ Tabelle 'mitarbeiter' erfolgreich erstellt")
        
        cursor.close()
        conn.close()
        
    except Exception as error:
        print(f"❌ Fehler beim Erstellen der Tabelle: {error}")

# Funktion zur main-Funktion hinzufügen
if __name__ == "__main__":
    verbindung_testen()
    tabelle_erstellen()
```

## Übung 3: Daten einfügen

Erstelle eine neue Funktion *daten_einfuegen*.
```python
def daten_einfuegen():
    """Fügt Testdaten in die Mitarbeiter-Tabelle ein"""
```

**Die SQL-Query:**
```sql
INSERT INTO mitarbeiter (vorname, nachname, abteilung, gehalt, einstellungsdatum)
VALUES (%s, %s, %s, %s, %s);
```

**Beispiel-Daten:**
```python
# Einzelner Mitarbeiter
mitarbeiter_data = ("Max", "Mustermann", "IT", 50000.00, "2023-01-15")

# Mehrere Mitarbeiter
mehrere_mitarbeiter = [
    ("Anna", "Schmidt", "Marketing", 45000.00, "2023-02-01"),
    ("Peter", "Weber", "IT", 55000.00, "2022-11-10"),
    ("Lisa", "Müller", "HR", 48000.00, "2023-03-20"),
    ("Tom", "Fischer", "Vertrieb", 52000.00, "2022-12-05")
]
```

**Die Query ausführen:**
```python
cursor.execute(insert_query, mitarbeiter_data)
# Oder für mehrere Datensätze
cursor.executemany(insert_query, mehrere_mitarbeiter)
```

**Erwartete Ausgabe:**
gebe mit print diese Info aus, wenn alles geklappt hat.
```
✅ Testdaten erfolgreich eingefügt
   Anzahl eingefügter Datensätze: 5
```

## Übung 4: Daten lesen und anzeigen

Erstelle eine neue Funktion *alle_mitarbeiter_anzeigen*.

```python
# ...
# Alle Mitarbeiter abfragen
select_query = "SELECT * FROM mitarbeiter ORDER BY nachname;"
cursor.execute(select_query)
# Alle Ergebnisse abrufen
mitarbeiter = cursor.fetchall()
```

Die variable *mitarbeiter* ist ein *iterable*
```python
for row in mitarbeiter:
    # ...
```
**Erwartete Ausgabe für `alle_mitarbeiter_anzeigen()`:**
```
📋 Alle Mitarbeiter:
--------------------------------------------------------------------------------
ID    Vorname      Nachname     Abteilung    Gehalt     Einstellung
--------------------------------------------------------------------------------
5     Tom          Fischer      Vertrieb     52000.00   2022-12-05
4     Lisa         Müller       HR           48000.00   2023-03-20
1     Max          Mustermann   IT           50000.00   2023-01-15
2     Anna         Schmidt      Marketing    45000.00   2023-02-01
3     Peter        Weber        IT           55000.00   2022-11-10

Insgesamt: 5 Mitarbeiter
```

## Übung 5: Daten suchen

Erstelle eine neue Funktion `alle_mitarbeiter_anzeigen(abteilung: str):`.

suche mit dieser query:
```sql
SELECT vorname, nachname, gehalt FROM mitarbeiter WHERE abteilung = %s;
```
```python
cursor.execute(search_query, (abteilung,))
```

In der main Funktion aufrufen:
```python
# Zur main-Funktion hinzufügen
if __name__ == "__main__":
    # ...
    mitarbeiter_suchen("IT")
```

**Erwartete Ausgabe für `mitarbeiter_suchen("IT")`:**
```
🔍 Mitarbeiter in der Abteilung 'IT':
----------------------------------------
Max Mustermann - 50000.00€
Peter Weber - 55000.00€
```

## ⚠️ Wichtige Hinweise

- **Immer `conn.commit()`** nach Änderungen (INSERT, UPDATE, DELETE)
- **Verbindungen schließen** mit `cursor.close()` und `conn.close()`
- **Parameter verwenden** (%s) statt String-Konkatenation für SQL-Injection-Schutz
- **Fehlerbehandlung** mit try-except für robusteren Code

## 🔧 Troubleshooting

**Container-Status prüfen?**
- `docker ps` - zeigt laufende Container
- `docker logs postgres-dev` - zeigt Container-Logs

**Verbindungsfehler?**
- Prüfe, ob der Docker-Container läuft: `docker ps`
- Container neu starten: `docker restart postgres-dev`
- Prüfe die Verbindungsparameter (Host: localhost, Port: 5432)

**Import-Fehler?**
- `pip install psycopg2-binary` ausführen
- Bei Problemen: `pip install psycopg2` (benötigt Compiler)