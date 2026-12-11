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

from unittest import mock

import pytest
from locopy import Database
from locopy.errors import DBError

ibm_db_dbi = pytest.importorskip("ibm_db_dbi")

DSN = "DATABASE=testdb;HOSTNAME=host;PORT=50000;PROTOCOL=TCPIP"


@mock.patch("ibm_db_dbi.connect")
def test_connect_passes_kwargs_through(mock_connect):
    db = Database(dbapi=ibm_db_dbi, dsn=DSN, user="u", password="p")
    db.connect()
    mock_connect.assert_called_once_with(dsn=DSN, user="u", password="p")


@mock.patch("ibm_db_dbi.connect", side_effect=Exception("boom"))
def test_connect_error_wrapped_in_dberror(mock_connect):
    db = Database(dbapi=ibm_db_dbi, dsn=DSN, user="u", password="p")
    with pytest.raises(DBError):
        db.connect()
