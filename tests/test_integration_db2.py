# MIT License
#
# Copyright (c) 2018 Capital One Services, LLC
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os

import pytest
from locopy import Database
from locopy.errors import DBError

ibm_db_dbi = pytest.importorskip("ibm_db_dbi")

DSN = os.environ.get("DB2_DSN")
USER = os.environ.get("DB2_USER")
PASSWORD = os.environ.get("DB2_PASSWORD")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not (DSN and USER and PASSWORD),
        reason="DB2_DSN, DB2_USER and DB2_PASSWORD are not set",
    ),
]

QUERY = "SELECT 1 AS id, 'a' AS name FROM SYSIBM.SYSDUMMY1"


@pytest.fixture()
def db():
    with Database(dbapi=ibm_db_dbi, dsn=DSN, user=USER, password=PASSWORD) as d:
        yield d


def test_column_names(db):
    db.execute(QUERY)
    assert db.column_names() == ["id", "name"]


def test_to_dataframe_pandas(db):
    db.execute(QUERY)
    df = db.to_dataframe()
    assert list(df.columns) == ["id", "name"]
    assert df.iloc[0]["id"] == 1
    assert df.iloc[0]["name"] == "a"


def test_to_dataframe_polars(db):
    db.execute(QUERY)
    df = db.to_dataframe(df_type="polars")
    assert df.columns == ["id", "name"]
    assert df["id"][0] == 1


def test_to_dict(db):
    db.execute(QUERY)
    assert list(db.to_dict()) == [{"id": 1, "name": "a"}]


def test_qmark_params(db):
    db.execute(
        "SELECT 1 AS id FROM SYSIBM.SYSDUMMY1 WHERE 1 = CAST(? AS INTEGER)",
        params=(1,),
    )
    assert list(db.to_dict()) == [{"id": 1}]


def test_bad_sql_raises_dberror(db):
    with pytest.raises(DBError):
        db.execute("SELECT * FROM table_that_does_not_exist")


@pytest.fixture()
def scratch_table(db):
    db.execute("CREATE TABLE locopy_txn_test (id INTEGER, name VARCHAR(10))")
    yield "locopy_txn_test"
    db.execute("DROP TABLE locopy_txn_test")


def test_commit_false_then_manual_commit(db, scratch_table):
    db.execute(
        "INSERT INTO locopy_txn_test VALUES (?, ?)", params=(1, "a"), commit=False
    )
    db.execute(
        "INSERT INTO locopy_txn_test VALUES (?, ?)", params=(2, "b"), commit=False
    )
    db.conn.commit()
    db.execute("SELECT id, name FROM locopy_txn_test ORDER BY id")
    assert list(db.to_dict()) == [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]
