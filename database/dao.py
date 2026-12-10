from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def read_all_magazzini():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM magazzino")
                result = []
                for row in cursor:
                    result.append(Magazzino(*row))
                return result
            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def read_rotte_by_year(year):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor()
            try:
                query = """select * 
                            from rotta r 
                            where anno<=%s"""
                cursor.execute(query, (year,))
                result = []
                for row in cursor:
                    result.append(Rotta(*row))
                return result
            finally:
                cursor.close()
        finally:
            conn.close()
