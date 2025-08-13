import socket
import struct
import time


def test_raw_postgresql_connection():
    """Testet PostgreSQL-Verbindung ohne psycopg - nur mit rohen Sockets"""

    host = "127.0.0.1"
    port = 5432
    user = "testuser"
    database = "testdb"

    print(f"🔍 Teste rohe TCP-Verbindung zu {host}:{port}")

    try:
        # 1. Socket erstellen und verbinden
        print("1. Erstelle Socket...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)

        print("2. Verbinde zum Server...")
        start_time = time.time()
        sock.connect((host, port))
        connect_time = time.time() - start_time
        print(f"   ✅ TCP-Verbindung erfolgreich nach {connect_time:.3f}s")

        # 2. PostgreSQL Startup Message senden
        print("3. Sende PostgreSQL Startup Message...")

        # Startup Message erstellen (PostgreSQL-Protokoll)
        protocol_version = struct.pack('!I', 196608)  # Version 3.0
        user_param = f"user\x00{user}\x00".encode('utf-8')
        database_param = f"database\x00{database}\x00".encode('utf-8')
        end_param = b'\x00'

        message_body = protocol_version + user_param + database_param + end_param
        message_length = struct.pack('!I', len(message_body) + 4)

        startup_message = message_length + message_body

        sock.send(startup_message)
        print("   ✅ Startup Message gesendet")

        # 3. Antwort vom Server lesen
        print("4. Warte auf Server-Antwort...")
        response = sock.recv(1024)

        if len(response) > 0:
            print(f"   ✅ Server-Antwort erhalten: {len(response)} bytes")

            # Ersten Byte analysieren (Message Type)
            if response[0:1] == b'R':
                print("   📋 Authentication Request erhalten")
                auth_type = struct.unpack('!I', response[5:9])[0]

                if auth_type == 0:
                    print("   ✅ Authentication: OK (kein Passwort nötig)")
                elif auth_type == 3:
                    print("   🔐 Authentication: Cleartext Password erforderlich")
                elif auth_type == 5:
                    print("   🔐 Authentication: MD5 Password erforderlich")
                else:
                    print(f"   🔐 Authentication: Type {auth_type}")

            elif response[0:1] == b'E':
                print("   ❌ Error Message vom Server")
                error_msg = response[5:].decode('utf-8', errors='ignore')
                print(f"   Fehler: {error_msg}")
            else:
                print(f"   📨 Unbekannte Message Type: {response[0:1]}")

        else:
            print("   ❌ Keine Antwort vom Server")

    except socket.timeout:
        print("   ❌ Timeout - Server antwortet nicht")
        return False

    except ConnectionRefused:
        print("   ❌ Verbindung abgelehnt - Server läuft nicht oder Port falsch")
        return False

    except socket.gaierror as e:
        print(f"   ❌ DNS/Host-Fehler: {e}")
        return False

    except Exception as e:
        print(f"   ❌ Unbekannter Fehler: {e}")
        return False

    finally:
        try:
            sock.close()
            print("5. Socket geschlossen")
        except:
            pass

    print("✅ Test abgeschlossen - PostgreSQL-Server ist erreichbar!")
    return True


def test_simple_tcp_connection():
    """Einfacher TCP-Verbindungstest ohne PostgreSQL-Protokoll"""

    host = "127.0.0.1"
    port = 5432

    print(f"🔍 Einfacher TCP-Test zu {host}:{port}")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)

        start_time = time.time()
        result = sock.connect_ex((host, port))
        connect_time = time.time() - start_time

        if result == 0:
            print(f"✅ TCP-Port ist offen und erreichbar ({connect_time:.3f}s)")
            sock.close()
            return True
        else:
            print(f"❌ TCP-Verbindung fehlgeschlagen (Error Code: {result})")
            return False

    except Exception as e:
        print(f"❌ TCP-Test Fehler: {e}")
        return False


def test_multiple_hosts():
    """Testet verschiedene Host-Varianten"""

    hosts = ["localhost", "127.0.0.1", "0.0.0.0"]
    port = 5432

    print("🔍 Teste verschiedene Host-Adressen:")

    for host in hosts:
        print(f"\n--- Teste {host} ---")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)

            start_time = time.time()
            result = sock.connect_ex((host, port))
            connect_time = time.time() - start_time

            if result == 0:
                print(f"✅ {host}:{port} erreichbar ({connect_time:.3f}s)")
            else:
                print(f"❌ {host}:{port} nicht erreichbar (Code: {result})")

            sock.close()

        except Exception as e:
            print(f"❌ {host}:{port} Fehler: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("PostgreSQL Raw Connection Test")
    print("=" * 60)

    # Test 1: Einfacher TCP-Test
    test_simple_tcp_connection()
    print()

    # Test 2: Verschiedene Hosts
    test_multiple_hosts()
    print()

    # Test 3: PostgreSQL-Protokoll Test
    test_raw_postgresql_connection()