import io
import zipfile
from unittest.mock import MagicMock, patch

import pytest
import requests

import ingest


def _response(json_data=None, content=b""):
    resp = MagicMock()
    resp.json.return_value = json_data
    resp.content = content
    resp.raise_for_status.return_value = None
    return resp


def _zip_bytes(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()


def test_get_download_link_returns_first_link_and_sends_params():
    resp = _response({"value": [{"Link": "https://example.com/a.zip"}]})
    with patch("ingest.requests.get", return_value=resp) as get:
        link = ingest.get_download_link("KEY", "202610")
    assert link == "https://example.com/a.zip"
    _, kwargs = get.call_args
    assert kwargs["headers"]["AccountKey"] == "KEY"
    assert kwargs["params"] == {"Date": "202610"}


def test_get_download_link_without_date_sends_no_params():
    resp = _response({"value": [{"Link": "x"}]})
    with patch("ingest.requests.get", return_value=resp) as get:
        ingest.get_download_link("KEY")
    assert get.call_args.kwargs["params"] == {}


def test_get_download_link_empty_result_raises():
    with patch("ingest.requests.get", return_value=_response({"value": []})):
        with pytest.raises(RuntimeError, match="no download link"):
            ingest.get_download_link("KEY", "201901")


def test_get_download_link_propagates_http_errors():
    resp = _response({})
    resp.raise_for_status.side_effect = requests.exceptions.HTTPError("401")
    with patch("ingest.requests.get", return_value=resp):
        with pytest.raises(requests.exceptions.HTTPError):
            ingest.get_download_link("BAD")


def test_download_csv_extracts_single_member():
    content = _zip_bytes({"transport_node_train_202610.csv": b"a,b\n1,2\n"})
    with patch("ingest.requests.get", return_value=_response(content=content)):
        data, name = ingest.download_csv("https://example.com/a.zip")
    assert data == b"a,b\n1,2\n"
    assert name == "transport_node_train_202610.csv"


def test_download_csv_rejects_multi_member_zip():
    content = _zip_bytes({"a.csv": b"1", "b.csv": b"2"})
    with patch("ingest.requests.get", return_value=_response(content=content)):
        with pytest.raises(RuntimeError, match="exactly one file"):
            ingest.download_csv("https://example.com/a.zip")
