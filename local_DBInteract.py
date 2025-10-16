import sqlite3
from sqlite3 import Error
# import pdb
import pandas as pd

def local_DBInteract(db_file, motive, sqlQry, data=[]):
    """ create a database connection to the SQLite database
        specified by db_file. Extracts the data as per sql query.
    :param db_file: database file
    :sqlQry: sql query. =table name in case of "update" and "append" motive.
    :motive: "fetch","update","append","delete"
    :data: required for all except "fetch" motive. For "update" and "append" motive, data is
    data should be as a Pandas DataFrame object.
    the data to be updated. For "delete" motive, data is the indexes to be deleted.
    :return data type is Pandas DataFrame
    """
    # pdb.set_trace() # Pause execution here with the debugger active.
    ##########################################################################
    # Set up database connection
    ##########################################################################
    conn = None
    try:
        conn = sqlite3.connect(db_file)
    except Error as e:
        return str(e)
    cur = conn.cursor()
    ##########################################################################
    # Fectching data from the database
    ##########################################################################
    if motive == "fetch":
        # fetch routine with error checking if incorrect sql statement is fed
        try:
            dataList = pd.read_sql_query(sqlQry, conn)
            return dataList
            cur.close()
            conn.close()
        except Exception as e:
            return str(e)
            cur.close()
            conn.close()
    ##########################################################################
    # append data to the database
    ##########################################################################
    elif motive == "append":
        # append routine with error checking if incorrect sql statement is fed
        try:
            data.to_sql(sqlQry, conn, if_exists= motive, index= False)
            return ("Success")
            cur.close()
            conn.close()
        except Exception as e:
            return str(e)
            cur.close()
            conn.close()
    ##########################################################################
    # delete data from the database
    ##########################################################################
    elif motive == "delete" or "update":
        try:
            cur.execute(sqlQry)
            conn.commit()
            return ("Success")
            cur.close()
            conn.close()
        except Exception as e:
            return str(e)
            cur.close()
            conn.close()

    # cur.execute(sql, taskData)
    # conn.commit() # Use this during update to commit changes to the databse
