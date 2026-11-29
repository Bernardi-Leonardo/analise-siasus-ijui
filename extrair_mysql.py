from getpass import getpass
from mysql.connector import connect, Error
import pandas as pd


def extrair_dados():
    try:
        with connect(
            host="localhost",
            user=input("Usuário MySQL (ex: root): "),
            password=getpass("Senha MySQL: "),
            database="siasus_ijui",
        ) as connection:
            print("Conexão estabelecida:", connection)
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM vw_siasus_ijui")
                df = pd.DataFrame(cursor.fetchall(), columns=cursor.column_names)

            df.to_csv("siasus_ijui.csv", index=False, encoding="utf-8")
            print(f"Exportação concluída! {len(df)} registos guardados em 'siasus_ijui.csv'.")
    except Error as e:
        print("Ocorreu um erro ao conectar com o BD:", e)


if __name__ == "__main__":
    extrair_dados()