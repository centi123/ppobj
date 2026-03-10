"""Tests for datetime family types."""

from __future__ import annotations

import datetime

from ppobj import to_dict


class TestDatetime:
    def test_datetime_naive(self):
        dt = datetime.datetime(2024, 1, 15, 10, 30, 0)
        assert to_dict(dt) == "2024-01-15T10:30:00"

    def test_datetime_with_microseconds(self):
        dt = datetime.datetime(2024, 6, 1, 12, 0, 0, 123456)
        assert to_dict(dt) == "2024-06-01T12:00:00.123456"

    def test_datetime_timezone_aware(self):
        dt = datetime.datetime(2024, 1, 1, 0, 0, 0, tzinfo=datetime.timezone.utc)
        assert to_dict(dt) == "2024-01-01T00:00:00+00:00"


class TestDate:
    def test_date(self):
        d = datetime.date(2024, 12, 25)
        assert to_dict(d) == "2024-12-25"

    def test_date_min(self):
        result = to_dict(datetime.date.min)
        assert isinstance(result, str)


class TestTime:
    def test_time(self):
        t = datetime.time(14, 30, 0)
        assert to_dict(t) == "14:30:00"

    def test_time_midnight(self):
        t = datetime.time(0, 0, 0)
        assert to_dict(t) == "00:00:00"

    def test_time_with_microseconds(self):
        t = datetime.time(12, 0, 0, 500000)
        assert to_dict(t) == "12:00:00.500000"


class TestTimedelta:
    def test_timedelta_simple(self):
        td = datetime.timedelta(days=5)
        result = to_dict(td)
        assert result["__type__"] == "timedelta"
        assert result["total_seconds"] == 432000.0
        assert result["str"] == "5 days, 0:00:00"

    def test_timedelta_complex(self):
        td = datetime.timedelta(days=1, hours=2, minutes=30, seconds=15)
        result = to_dict(td)
        assert result["total_seconds"] == 95415.0

    def test_timedelta_zero(self):
        td = datetime.timedelta()
        result = to_dict(td)
        assert result["total_seconds"] == 0.0

    def test_timedelta_negative(self):
        td = datetime.timedelta(days=-1)
        result = to_dict(td)
        assert result["total_seconds"] == -86400.0
