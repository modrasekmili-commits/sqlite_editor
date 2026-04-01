import cmd
import sqlite3
import os

class SQLiteTool(cmd.Cmd):
    intro = 'Vítejte v SQLite DB nástroji. Napište help nebo ? pro nápovědu.\n'
    prompt = '(sqlite) '

    def __init__(self):
        super().__init__()
        self.conn = None
        self.db_name = None

    def check_connection(self):
        if not self.conn:
            print("Chyba: Nejdříve se připojte k databázi pomocí příkazu 'connect <nazev_db>'.")
            return False
        return True

    def do_connect(self, arg):
        """Připojí se k existující databázi: connect <nazev_souboru.db>"""
        if not arg:
            print("Chyba: Zadejte název databáze.")
            return
        try:
            if self.conn:
                self.conn.close()
            self.conn = sqlite3.connect(arg)
            self.db_name = arg
            self.prompt = f'(sqlite: {arg}) '
            print(f"Úspěšně připojeno k databázi: {arg}")
        except sqlite3.Error as e:
            print(f"Chyba při připojování k databázi: {e}")

    def do_create_db(self, arg):
        """1. Vytvoří databázi (nebo se připojí k existující): create_db <nazev_souboru.db>"""
        self.do_connect(arg)

    def do_drop_db(self, arg):
        """2. Smaže databázi: drop_db <nazev_souboru.db>"""
        if not arg:
            print("Chyba: Zadejte název databáze ke smazání.")
            return
        if self.db_name == arg:
            self.conn.close()
            self.conn = None
            self.db_name = None
            self.prompt = '(sqlite) '
            print(f"Odpojeno od databáze {arg}.")

        try:
            if os.path.exists(arg):
                os.remove(arg)
                print(f"Databáze '{arg}' byla úspěšně smazána.")
            else:
                print(f"Chyba: Databáze '{arg}' neexistuje.")
        except Exception as e:
            print(f"Chyba při mazání databáze: {e}")

    def do_create_table(self, arg):
        """3a. Vytvoří tabulku: create_table <nazev_tabulky> (<sloupce...>)"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte definici tabulky, např.: create_table users (id int, name text)")
            return
        self.execute_sql(f"CREATE TABLE {arg}")

    def do_alter_table(self, arg):
        """3b. Upraví tabulku: alter_table <nazev_tabulky> ADD COLUMN <sloupec>"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte definici, např.: alter_table users ADD COLUMN age int")
            return
        self.execute_sql(f"ALTER TABLE {arg}")

    def do_drop_table(self, arg):
        """3c. Smaže tabulku: drop_table <nazev_tabulky>"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte název tabulky.")
            return
        self.execute_sql(f"DROP TABLE {arg}")

    def do_show_code(self, arg):
        """4. Ukáže zdrojový kód tabulky (DDL): show_code <nazev_tabulky>"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte název tabulky.")
            return
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (arg,))
            result = cursor.fetchone()
            if result and result[0]:
                print(f"Zdrojový kód (DDL) pro tabulku '{arg}':")
                print("-" * 50)
                print(result[0])
                print("-" * 50)
            else:
                print(f"Tabulka '{arg}' nebyla nalezena.")
        except sqlite3.Error as e:
            print(f"Chyba SQL: {e}")

    def do_select(self, arg):
        """5. Jednoduchý select na tabulce: select <nazev_tabulky> [limit]
        Příklad: select users 5"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte název tabulky.")
            return

        parts = arg.split()
        table_name = parts[0]
        limit = 10
        if len(parts) > 1:
            try:
                limit = int(parts[1])
            except ValueError:
                print("Chyba: Limit musí být číslo.")
                return

        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        print(f"Spouštím: {query}")
        self.execute_sql(query)

    def do_sql(self, arg):
        """6. SQL editor (libovolný SQL dotaz): sql <vas_sql_dotaz>
        Příklad: sql INSERT INTO users (name) VALUES ('Alice')"""
        if not self.check_connection(): return
        if not arg:
            print("Chyba: Zadejte SQL dotaz.")
            return
        self.execute_sql(arg)

    def execute_sql(self, query):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            if query.strip().upper().startswith("SELECT") or query.strip().upper().startswith("PRAGMA"):
                rows = cursor.fetchall()
                if rows:
                    col_names = [description[0] for description in cursor.description]
                    print(" | ".join(col_names))
                    print("-" * 50)
                    for row in rows:
                        print(" | ".join(str(val) for val in row))
                else:
                    print("Žádné výsledky.")
            else:
                self.conn.commit()
                print("Dotaz byl úspěšně proveden.")
        except sqlite3.Error as e:
            print(f"Chyba SQL: {e}")

    def do_tables(self, arg):
        """Zobrazí seznam tabulek v aktuální databázi: tables"""
        if not self.check_connection(): return
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            rows = cursor.fetchall()
            if rows:
                print("Tabulky v databázi:")
                for row in rows:
                    print(f"- {row[0]}")
            else:
                print("Databáze neobsahuje žádné tabulky.")
        except sqlite3.Error as e:
            print(f"Chyba SQL: {e}")

    def do_exit(self, arg):
        """Ukončí program."""
        if self.conn:
            self.conn.close()
        print("Na shledanou!")
        return True

    def do_quit(self, arg):
        """Ukončí program."""
        return self.do_exit(arg)

if __name__ == '__main__':
    try:
        SQLiteTool().cmdloop()
    except KeyboardInterrupt:
        print("\nUkončeno uživatelem.")
