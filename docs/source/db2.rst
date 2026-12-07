IBM Db2 Examples
==================

IBM Db2 integration with locopy through the Database class through ibm_db_dbi driver. This page shows how to connect, run queries and read the results as DataFrames or dictionaries. 
Essentially the same workflow locopy has with other databases, but this specifically supports Db2. 


Install the driver with the ``db2`` extra:


.. code-block:: bash

    pip install "locopy[db2]"


The following documentation examples have placholder values and table names. Make sure to replace with your own.


Run a query and get a DataFrame
-------------------------------

.. code-block:: python

    import ibm_db_dbi
    import locopy

    dsn = "DATABASE=mydb;HOSTNAME=db2.example.com;PORT=50000;PROTOCOL=TCPIP;"

    with locopy.Database(dbapi=ibm_db_dbi, dsn=dsn, user="userid", password="password") as db:
        db.execute("SELECT id, name FROM myschema.mytable")
        df = db.to_dataframe()
    print(df)


Connect with a DSN
------------------

Pass a ``dsn`` to connect. The ``dsn`` can be a DSN alias or a full ``KEY=VALUE;`` connection
string. ``ibm_db_dbi.connect`` requires it, so connection details such as ``host``, ``port``
and ``database`` must go inside the ``dsn``.


Use query parameters
--------------------

``ibm_db_dbi`` uses ``?`` placeholders, not ``%s``:

.. code-block:: python

    db.execute("SELECT * FROM myschema.mytable WHERE id = ?", params=(1,))

Get the results as dictionaries
-------------------------------

``to_dict`` yields one dictionary per row, keyed by lowercase column names:

.. code-block:: python

    db.execute("SELECT id, name FROM myschema.mytable")
    for row in db.to_dict():
        print(row)


Group statements into one transaction
-------------------------------------

``execute`` commits after each statement by default. Pass ``commit=False`` to group several
statements, then call ``db.conn.commit()`` to commit them together:

.. code-block:: python

    db.execute("INSERT INTO myschema.mytable VALUES (?, ?)", params=(1, "a"), commit=False)
    db.execute("INSERT INTO myschema.mytable VALUES (?, ?)", params=(2, "b"), commit=False)
    db.conn.commit()